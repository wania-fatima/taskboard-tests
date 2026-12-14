"""Selenium test suite for the TaskBoard web application (headless Chrome)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from conftest import (
    add_task,
    click_and_wait_reload,
    find_task,
    flash_text,
    open_home,
    unique_title,
)


# 1
def test_home_page_title(driver, base_url):
    open_home(driver, base_url)
    assert "TaskBoard" in driver.title


# 2
def test_home_page_heading(driver, base_url):
    open_home(driver, base_url)
    assert driver.find_element(By.ID, "page-heading").text == "My Tasks"


# 3
def test_add_form_elements_present(driver, base_url):
    open_home(driver, base_url)
    assert driver.find_element(By.ID, "task-title").is_displayed()
    assert driver.find_element(By.ID, "task-priority").is_displayed()
    assert driver.find_element(By.ID, "add-btn").is_displayed()


# 4
def test_add_task_appears_in_list(driver, base_url):
    title = unique_title("Add")
    add_task(driver, base_url, title)
    assert find_task(driver, title) is not None


# 5
def test_add_task_shows_success_message(driver, base_url):
    add_task(driver, base_url, unique_title("Msg"))
    assert "Task added successfully." in flash_text(driver)


# 6
def test_empty_title_shows_error(driver, base_url):
    open_home(driver, base_url)
    click_and_wait_reload(driver, driver.find_element(By.ID, "add-btn"))
    assert "Task title cannot be empty." in flash_text(driver)


# 7
def test_whitespace_title_shows_error(driver, base_url):
    open_home(driver, base_url)
    driver.find_element(By.ID, "task-title").send_keys("     ")
    click_and_wait_reload(driver, driver.find_element(By.ID, "add-btn"))
    assert "Task title cannot be empty." in flash_text(driver)


# 8
def test_too_long_title_shows_error(driver, base_url):
    open_home(driver, base_url)
    driver.find_element(By.ID, "task-title").send_keys("x" * 150)
    click_and_wait_reload(driver, driver.find_element(By.ID, "add-btn"))
    assert "at most 100 characters" in flash_text(driver)


# 9
def test_task_priority_is_saved(driver, base_url):
    title = unique_title("Prio")
    add_task(driver, base_url, title, priority="High")
    task = find_task(driver, title)
    assert task.find_element(By.CLASS_NAME, "priority").text == "High"


# 10
def test_complete_task(driver, base_url):
    title = unique_title("Done")
    add_task(driver, base_url, title)
    click_and_wait_reload(driver, find_task(driver, title).find_element(By.CLASS_NAME, "toggle-btn"))
    task = find_task(driver, title)
    assert "done" in task.get_attribute("class")
    assert task.find_element(By.CLASS_NAME, "toggle-btn").text == "Undo"


# 11
def test_undo_completed_task(driver, base_url):
    title = unique_title("Undo")
    add_task(driver, base_url, title)
    click_and_wait_reload(driver, find_task(driver, title).find_element(By.CLASS_NAME, "toggle-btn"))
    click_and_wait_reload(driver, find_task(driver, title).find_element(By.CLASS_NAME, "toggle-btn"))
    assert "done" not in find_task(driver, title).get_attribute("class")


# 12
def test_edit_task_title_and_priority(driver, base_url):
    old, new = unique_title("Old"), unique_title("New")
    add_task(driver, base_url, old)
    click_and_wait_reload(driver, find_task(driver, old).find_element(By.CLASS_NAME, "edit-link"))
    assert driver.find_element(By.ID, "page-heading").text == "Edit Task"
    field = driver.find_element(By.ID, "edit-title")
    field.clear()
    field.send_keys(new)
    Select(driver.find_element(By.ID, "edit-priority")).select_by_visible_text("Low")
    click_and_wait_reload(driver, driver.find_element(By.ID, "save-btn"))
    assert find_task(driver, old) is None
    task = find_task(driver, new)
    assert task is not None
    assert task.find_element(By.CLASS_NAME, "priority").text == "Low"


# 13
def test_edit_with_empty_title_shows_error(driver, base_url):
    title = unique_title("EditErr")
    add_task(driver, base_url, title)
    click_and_wait_reload(driver, find_task(driver, title).find_element(By.CLASS_NAME, "edit-link"))
    driver.find_element(By.ID, "edit-title").clear()
    click_and_wait_reload(driver, driver.find_element(By.ID, "save-btn"))
    assert "Task title cannot be empty." in flash_text(driver)
    assert driver.find_element(By.ID, "page-heading").text == "Edit Task"


# 14
def test_cancel_edit_returns_home(driver, base_url):
    title = unique_title("Cancel")
    add_task(driver, base_url, title)
    click_and_wait_reload(driver, find_task(driver, title).find_element(By.CLASS_NAME, "edit-link"))
    click_and_wait_reload(driver, driver.find_element(By.ID, "cancel-link"))
    assert driver.find_element(By.ID, "page-heading").text == "My Tasks"
    assert find_task(driver, title) is not None


# 15
def test_delete_task(driver, base_url):
    title = unique_title("Delete")
    add_task(driver, base_url, title)
    click_and_wait_reload(driver, find_task(driver, title).find_element(By.CLASS_NAME, "delete-btn"))
    assert find_task(driver, title) is None
    assert "Task deleted." in flash_text(driver)


# 16
def test_search_finds_task(driver, base_url):
    title = unique_title("Search")
    add_task(driver, base_url, title)
    other = unique_title("Other")
    add_task(driver, base_url, other)
    driver.find_element(By.ID, "search").send_keys(title)
    click_and_wait_reload(driver, driver.find_element(By.ID, "search-btn"))
    assert find_task(driver, title) is not None
    assert find_task(driver, other) is None


# 17
def test_search_with_no_results(driver, base_url):
    open_home(driver, base_url)
    driver.find_element(By.ID, "search").send_keys("zz-no-such-task-" + unique_title())
    click_and_wait_reload(driver, driver.find_element(By.ID, "search-btn"))
    assert driver.find_element(By.ID, "no-tasks").text == "No tasks found."


# 18
def test_total_count_increases_after_add(driver, base_url):
    open_home(driver, base_url)
    before = int(driver.find_element(By.ID, "count-total").text)
    add_task(driver, base_url, unique_title("Count"))
    after = int(driver.find_element(By.ID, "count-total").text)
    assert after == before + 1


# 19
def test_task_persists_after_reload(driver, base_url):
    """Data is stored in MySQL, so it must survive a fresh page load."""
    title = unique_title("Persist")
    add_task(driver, base_url, title)
    driver.delete_all_cookies()
    open_home(driver, base_url)
    assert find_task(driver, title) is not None


# 20
def test_clear_completed_removes_done_tasks(driver, base_url):
    done_title, open_title = unique_title("ClearDone"), unique_title("KeepOpen")
    add_task(driver, base_url, done_title)
    add_task(driver, base_url, open_title)
    click_and_wait_reload(driver, find_task(driver, done_title).find_element(By.CLASS_NAME, "toggle-btn"))
    click_and_wait_reload(driver, driver.find_element(By.ID, "clear-completed-btn"))
    assert find_task(driver, done_title) is None
    assert find_task(driver, open_title) is not None


# 21
def test_about_page_navigation(driver, base_url):
    open_home(driver, base_url)
    click_and_wait_reload(driver, driver.find_element(By.ID, "nav-about"))
    assert driver.find_element(By.ID, "page-heading").text == "About TaskBoard"
    assert "MySQL" in driver.find_element(By.ID, "about-text").text


# 22
def test_about_back_link(driver, base_url):
    driver.get(base_url + "/about")
    click_and_wait_reload(driver, driver.find_element(By.ID, "back-link"))
    assert driver.find_element(By.ID, "page-heading").text == "My Tasks"


# 23
def test_unknown_page_shows_404(driver, base_url):
    driver.get(base_url + "/this-page-does-not-exist")
    assert "404" in driver.find_element(By.ID, "page-heading").text


# 24
def test_health_endpoint_reports_database_connected(driver, base_url):
    driver.get(base_url + "/health")
    body = driver.find_element(By.TAG_NAME, "body").text
    assert '"status":"ok"' in body.replace(" ", "")
    assert "connected" in body
