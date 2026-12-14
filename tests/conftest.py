import os
import uuid

import pytest
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "http://localhost").rstrip("/")


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,900")
    if os.environ.get("CHROME_BIN"):
        options.binary_location = os.environ["CHROME_BIN"]

    driver_path = os.environ.get("CHROMEDRIVER_PATH")
    service = Service(executable_path=driver_path) if driver_path else Service()
    drv = webdriver.Chrome(service=service, options=options)
    drv.implicitly_wait(2)
    yield drv
    drv.quit()


# ---------- helpers ----------

def unique_title(prefix="Task"):
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def wait(driver, timeout=10):
    return WebDriverWait(driver, timeout)


def click_and_wait_reload(driver, element):
    """Click an element that submits a form/link and wait for the new page.

    The old page's <html> element becomes stale once the browser has navigated.
    Newer Chrome versions may report a generic WebDriverException instead of
    StaleElementReferenceException while the old document is being torn down,
    so both are treated as "the old page is gone".
    """
    old_page = driver.find_element(By.TAG_NAME, "html")
    element.click()

    def old_page_gone(_):
        try:
            old_page.is_enabled()
            return False
        except (StaleElementReferenceException, WebDriverException):
            return True

    wait(driver).until(old_page_gone)
    WebDriverWait(driver, 10, ignored_exceptions=(WebDriverException,)).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


def open_home(driver, base_url):
    driver.get(base_url + "/")
    wait(driver).until(EC.presence_of_element_located((By.ID, "add-form")))


def add_task(driver, base_url, title, priority="Medium"):
    open_home(driver, base_url)
    driver.find_element(By.ID, "task-title").send_keys(title)
    from selenium.webdriver.support.ui import Select
    Select(driver.find_element(By.ID, "task-priority")).select_by_visible_text(priority)
    click_and_wait_reload(driver, driver.find_element(By.ID, "add-btn"))


def find_task(driver, title):
    """Return the <li> of the task with the exact title, or None."""
    for li in driver.find_elements(By.CSS_SELECTOR, "#task-list li.task"):
        if li.find_element(By.CLASS_NAME, "task-title").text == title:
            return li
    return None


def flash_text(driver):
    alerts = driver.find_elements(By.CSS_SELECTOR, ".alert")
    return " ".join(a.text for a in alerts)
