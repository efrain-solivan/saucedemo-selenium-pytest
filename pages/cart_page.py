from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    CHECKOUT = (By.ID, "checkout")
    CONTINUE_SHOPPING = (By.ID, "continue-shopping")

    def names(self):
        self.wait_for_url("/cart.html")
        # The URL changes before React draws the cart, and the inventory page
        # uses the same item-name locator. Wait for a cart-only element first so
        # we never read the old page's nodes, then read with stale retries.
        self.find(self.CHECKOUT)
        return self.texts(self.ITEM_NAMES)

    def checkout(self):
        self.click(self.CHECKOUT)
