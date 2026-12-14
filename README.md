# TaskBoard – Selenium Test Suite

24 automated UI tests for [taskboard-app](https://github.com/wania-fatima/taskboard-app), written in Python with Selenium + pytest, running **headless Chrome**.

Run in Docker (as Jenkins does):

```bash
docker build -t taskboard-selenium-tests .
docker run --rm --shm-size=1g --network todoapp_default -e BASE_URL=http://web:5000 -v "$PWD/results:/results" taskboard-selenium-tests
```
