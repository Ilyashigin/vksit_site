"""
E2E smoke tests для веб-приложения учёта участия в мероприятиях.

Перед запуском:
1. Установить зависимости: pip install selenium pytest
2. Запустить Flask-приложение из PyCharm (app.py).
3. Убедиться, что сайт доступен по адресу http://127.0.0.1:5000
4. Запустить: pytest -v selenium_tests.py

По умолчанию используется Chrome. Для другого адреса задайте BASE_URL.
Для запуска без окна браузера задайте HEADLESS=1.
"""
import os
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:5000").rstrip("/")
HEADLESS = os.getenv("HEADLESS", "0") == "1"


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-gpu")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(2)
    yield browser
    browser.quit()


def wait_for_page(driver, heading):
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//*[contains(@class,'page-title') and normalize-space()='{heading}']")
        )
    )


def test_main_redirects_to_teachers_page(driver):
    driver.get(BASE_URL + "/")
    wait_for_page(driver, "Педагогические работники")
    assert driver.current_url.rstrip("/").endswith("/teachers")


@pytest.mark.parametrize(
    ("path", "heading"),
    [
        ("/teachers", "Педагогические работники"),
        ("/students", "Студенты"),
        ("/users", "Участники"),
        ("/events", "Мероприятия"),
        ("/levels", "Уровни мероприятий"),
    ],
)
def test_main_sections_are_available(driver, path, heading):
    driver.get(BASE_URL + path)
    wait_for_page(driver, heading)


def test_users_page_opens_student_creation_form(driver):
    driver.get(BASE_URL + "/users")
    wait_for_page(driver, "Участники")

    driver.find_element(
        By.XPATH, "//button[contains(., 'Добавить студента')]"
    ).click()

    modal = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "userModal"))
    )
    assert "modal--open" in modal.get_attribute("class")
    assert modal.find_element(By.ID, "m_full_name").is_displayed()
    assert modal.find_element(By.ID, "m_group").is_displayed()


def test_events_page_opens_event_creation_form(driver):
    driver.get(BASE_URL + "/events")
    wait_for_page(driver, "Мероприятия")

    driver.find_element(
        By.XPATH, "//button[contains(., 'Добавить мероприятие')]"
    ).click()

    modal = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "eventModal"))
    )
    assert "modal--open" in modal.get_attribute("class")
    assert modal.find_element(By.ID, "m_name").is_displayed()
    assert modal.find_element(By.ID, "m_level").is_displayed()
    assert modal.find_element(By.ID, "m_date").is_displayed()


def test_navigation_dropdown_contains_reference_pages(driver):
    driver.get(BASE_URL + "/teachers")
    driver.find_element(By.CSS_SELECTOR, "[data-dropdown-toggle]").click()

    menu = driver.find_element(By.CSS_SELECTOR, ".dropdown__menu")
    assert "dropdown__menu--open" in menu.get_attribute("class")

    links = menu.find_elements(By.TAG_NAME, "a")
    hrefs = {link.get_attribute("href") for link in links}
    assert BASE_URL + "/users" in hrefs
    assert BASE_URL + "/events" in hrefs
    assert BASE_URL + "/levels" in hrefs
