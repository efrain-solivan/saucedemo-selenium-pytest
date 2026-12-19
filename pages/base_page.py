from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    """Shared waits and helpers. Every locator lives in a page class, never in a test."""

    ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        self.wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def texts(self, locator, timeout=5):
        """Text of every match, once there is at least one and none is blank.

        React swaps nodes while it re-renders (after a sort, or right after a
        page change), so a node found a moment ago can be gone when we read it.
        Treat that StaleElementReferenceException as "not ready yet" and read
        again. On timeout return what is on screen now, so the test's
        assertion shows the real state instead of a bare TimeoutException.
        """
        def ready(driver):
            values = [e.text for e in driver.find_elements(*locator)]
            return values if values and all(values) else False
        try:
            return WebDriverWait(
                self.driver, timeout,
                ignored_exceptions=[StaleElementReferenceException],
            ).until(ready)
        except TimeoutException:
            return [e.text for e in self.driver.find_elements(*locator)]

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def error_text(self):
        return self.find(self.ERROR).text

    def wait_for_url(self, fragment):
        self.wait.until(EC.url_contains(fragment))
