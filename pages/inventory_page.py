from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from pages.base_page import BasePage


class InventoryPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SORT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    MENU = (By.ID, "react-burger-menu-btn")
    LOGOUT = (By.ID, "logout_sidebar_link")

    @staticmethod
    def _slug(name):
        return name.lower().replace(" ", "-")

    def is_loaded(self):
        self.wait_for_url("/inventory.html")
        return self.find(self.TITLE).text == "Products"

    def _texts(self, locator):
        # Presence alone is not enough on a slow render: wait until every
        # matched element actually has text before reading it.
        def ready(driver):
            texts = [e.text for e in driver.find_elements(*locator)]
            return texts if texts and all(texts) else False
        return self.wait.until(ready)

    def names(self):
        return self._texts(self.ITEM_NAMES)

    def prices(self):
        return [float(t.lstrip("$")) for t in self._texts(self.ITEM_PRICES)]

    def sort_by(self, value):
        Select(self.find(self.SORT)).select_by_value(value)
        # Selecting an option re-renders the list asynchronously, so wait
        # until the order actually matches the chosen sort instead of
        # reading whatever order happens to be on screen. On timeout
        # (e.g. problem_user's seeded sorting defect) return anyway and
        # let the caller's assertion report the real order.
        orderings = {
            "az": (self.names, False),
            "za": (self.names, True),
            "lohi": (self.prices, False),
            "hilo": (self.prices, True),
        }
        read, reverse = orderings[value]
        try:
            WebDriverWait(self.driver, 5).until(
                lambda _: read() == sorted(read(), reverse=reverse))
        except TimeoutException:
            pass

    def add(self, name):
        self.click((By.ID, f"add-to-cart-{self._slug(name)}"))

    def remove(self, name):
        self.click((By.ID, f"remove-{self._slug(name)}"))

    def cart_count(self):
        badges = self.driver.find_elements(*self.CART_BADGE)
        return int(badges[0].text) if badges and badges[0].text else 0

    def wait_for_cart_count(self, expected):
        # The badge updates asynchronously after add/remove, so poll for
        # the expected value; on timeout return the actual count so the
        # assertion failure shows what was really displayed.
        try:
            WebDriverWait(self.driver, 5).until(
                lambda _: self.cart_count() == expected)
        except TimeoutException:
            pass
        return self.cart_count()

    def open_cart(self):
        self.click(self.CART_LINK)

    def logout(self):
        self.click(self.MENU)
        self.click(self.LOGOUT)
