# Test runner image: Python + Chromium + ChromeDriver (headless)
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium chromium-driver \
 && rm -rf /var/lib/apt/lists/*

ENV CHROME_BIN=/usr/bin/chromium \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver \
    HOME=/tmp \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# BASE_URL is passed in by Jenkins; results are written to /results
CMD ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=/results/results.xml"]
