"""
test_login.py
=============
Automated UI test suite for the Login page of https://www.saucedemo.com

Concepts demonstrated:
  - pytest fixtures for browser lifecycle management (setup / teardown)
  - Selenium WebDriver for browser automation
  - Explicit waits (WebDriverWait + expected_conditions) to avoid flaky tests
  - Positive and negative test cases
  - Assertion-driven validation
  - Page Object-style locator constants for easy maintenance
"""

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options


# ---------------------------------------------------------------------------
# Configuration constants
# Keeping all selectors and test data in one place makes future updates easy.
# ---------------------------------------------------------------------------
BASE_URL = "https://www.saucedemo.com"

# Locators — using CSS / ID selectors that are stable across page loads
LOCATOR_USERNAME     = (By.ID, "user-name")
LOCATOR_PASSWORD     = (By.ID, "password")
LOCATOR_LOGIN_BUTTON = (By.ID, "login-button")
LOCATOR_ERROR_MSG    = (By.CSS_SELECTOR, "[data-test='error']")
LOCATOR_INVENTORY    = (By.ID, "inventory_container")          # visible after login

# Test credentials  (SauceDemo provides these publicly for testing purposes)
VALID_USER     = "standard_user"
VALID_PASSWORD = "secret_sauce"
INVALID_USER   = "invalid_user"
INVALID_PASS   = "wrong_password"

EXPECTED_TITLE = "Swag Labs"
EXPECTED_ERROR_TEXT = "Username and password do not match"


# ---------------------------------------------------------------------------
# pytest Fixture — Browser lifecycle
# ---------------------------------------------------------------------------
@pytest.fixture(scope="function")
def driver():
    """
    Fixture: sets up a headless Chrome WebDriver before every test function
    and tears it down afterwards — even if the test fails.

    scope="function"  → a fresh browser instance per test (test isolation).
    Using headless mode so the suite can run on CI/CD servers without a GUI.
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")   # run without opening a visible window
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")

    # Selenium 4 manages ChromeDriver automatically via Selenium Manager —
    # no need to specify a driver path manually.
    browser = webdriver.Chrome(options=chrome_options)
    browser.implicitly_wait(5)   # fallback wait for element lookups

    yield browser  # hand the driver to the test function

    # Teardown — runs after every test regardless of pass/fail
    browser.quit()


# ---------------------------------------------------------------------------
# Helper — navigate to the login page
# ---------------------------------------------------------------------------
def open_login_page(driver):
    """Navigate to the SauceDemo login page and verify the page title."""
    driver.get(BASE_URL)

    # Explicit wait: ensures the login button is present before proceeding
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(LOCATOR_LOGIN_BUTTON)
    )


def perform_login(driver, username: str, password: str):
    """
    Reusable login helper.

    Concept — DRY (Don't Repeat Yourself): extracting shared steps into a
    helper prevents duplication across test cases and simplifies maintenance.
    """
    driver.find_element(*LOCATOR_USERNAME).clear()
    driver.find_element(*LOCATOR_USERNAME).send_keys(username)

    driver.find_element(*LOCATOR_PASSWORD).clear()
    driver.find_element(*LOCATOR_PASSWORD).send_keys(password)

    driver.find_element(*LOCATOR_LOGIN_BUTTON).click()


# ===========================================================================
# TEST CASES
# ===========================================================================

class TestPageTitle:
    """TC-001: Verify the login page loads with the correct browser title."""

    def test_page_title_is_correct(self, driver):
        """
        Steps:
          1. Navigate to the SauceDemo URL.
          2. Read the browser's <title> element.
          3. Assert it matches the expected value.

        Why this matters: A wrong title can indicate the wrong environment
        is being tested (e.g., staging vs. production).
        """
        open_login_page(driver)

        actual_title = driver.title
        assert actual_title == EXPECTED_TITLE, (
            f"Expected page title '{EXPECTED_TITLE}' but got '{actual_title}'"
        )


class TestSuccessfulLogin:
    """TC-002: Verify a valid user can log in and reach the product inventory."""

    def test_valid_credentials_redirect_to_inventory(self, driver):
        """
        Steps:
          1. Open the login page.
          2. Enter valid username and password.
          3. Click the Login button.
          4. Assert the inventory container is displayed (successful redirect).

        Concept — Positive Test Case: validates the happy path / expected
        behaviour of the system under normal operating conditions.
        """
        open_login_page(driver)
        perform_login(driver, VALID_USER, VALID_PASSWORD)

        # Explicit wait: wait until the inventory container appears
        inventory = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(LOCATOR_INVENTORY)
        )

        assert inventory.is_displayed(), (
            "Inventory page was NOT displayed after a valid login attempt."
        )

    def test_url_changes_after_successful_login(self, driver):
        """
        Additional positive check: the URL should change to /inventory.html
        after a successful login, confirming navigation occurred.
        """
        open_login_page(driver)
        perform_login(driver, VALID_USER, VALID_PASSWORD)

        WebDriverWait(driver, 10).until(EC.url_contains("inventory"))

        assert "inventory" in driver.current_url, (
            f"Expected URL to contain 'inventory' but got: {driver.current_url}"
        )


class TestFailedLogin:
    """TC-003: Verify that invalid credentials produce the correct error message."""

    def test_invalid_credentials_show_error(self, driver):
        """
        Steps:
          1. Open the login page.
          2. Enter an invalid username / password combination.
          3. Click Login.
          4. Assert the error message is visible and contains the expected text.

        Concept — Negative Test Case: validates that the system handles
        incorrect input gracefully and provides meaningful feedback.
        """
        open_login_page(driver)
        perform_login(driver, INVALID_USER, INVALID_PASS)

        # Wait for the error banner to appear
        error_element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(LOCATOR_ERROR_MSG)
        )

        assert error_element.is_displayed(), (
            "Error message was NOT displayed after an invalid login attempt."
        )
        assert EXPECTED_ERROR_TEXT in error_element.text, (
            f"Expected error text '{EXPECTED_ERROR_TEXT}' but got: '{error_element.text}'"
        )

    def test_invalid_login_does_not_navigate_away(self, driver):
        """
        Boundary check: after a failed login the user should remain on the
        login page, not be redirected anywhere else.
        """
        open_login_page(driver)
        perform_login(driver, INVALID_USER, INVALID_PASS)

        WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located(LOCATOR_ERROR_MSG)
        )

        assert driver.current_url == BASE_URL + "/", (
            f"User was unexpectedly redirected. Current URL: {driver.current_url}"
        )

    def test_empty_credentials_show_error(self, driver):
        """
        Edge-case test: clicking Login with no credentials entered should
        also display a validation error, not crash the page.
        """
        open_login_page(driver)
        perform_login(driver, "", "")   # empty strings — no input at all

        error_element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(LOCATOR_ERROR_MSG)
        )

        assert error_element.is_displayed(), (
            "No error message shown for empty credential submission."
        )
        # SauceDemo shows "Username is required" for a blank username
        assert "required" in error_element.text.lower(), (
            f"Unexpected error text for empty credentials: '{error_element.text}'"
        )
