"""Shopping cart verification and cleanup interactions."""

from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulate cart state reads and cleanup actions."""

    def __init__(self, page: Page, base_url: str):
        """Initialize shopping cart locators."""
        super().__init__(page, base_url)
        self.header_cart_link = page.locator("#header a[href='/view_cart']")
        self.cart_table = page.locator("#cart_info_table")
        self.cart_rows = page.locator("#cart_info_table tbody tr")
        self.delete_item_buttons = page.locator("#cart_info_table .cart_delete a.cart_quantity_delete")
        self.proceed_to_checkout_button = page.locator("#do_action a.check_out")
        self.checkout_modal = page.locator("#checkoutModal")
        self.continue_on_cart_button = page.locator("#checkoutModal button.close-checkout-modal")
        self.empty_cart_message = page.locator("#empty_cart")
        self.unavailable_alert = page.locator("[data-qa='cart-unavailable-alert']")

    def open_cart(self) -> None:
        """Navigate to the shopping cart page."""
        self.open("/view_cart")

    def get_item_row(self, product_name: str):
        """Return the first cart row matching the supplied product name."""
        return self.cart_rows.filter(has_text=product_name).first

    def verify_item_and_quantity(self, expected_name: str, expected_qty: int) -> None:
        """Assert that a cart row exists with the expected quantity."""
        row = self.get_item_row(expected_name)
        expect(row).to_be_visible()
        qty_text = row.locator(".cart_quantity button").inner_text().strip()
        assert int(qty_text) == expected_qty, f"Expected qty {expected_qty}, got {qty_text}"

    def delete_item(self, product_name: str) -> None:
        """Delete a named cart row and wait for it to disappear."""
        row = self.get_item_row(product_name)
        expect(row).to_be_visible()
        row.locator(".cart_delete a.cart_quantity_delete").click()
        expect(row).to_be_hidden()

    def clear_cart_if_not_empty(self) -> None:
        """Open the cart and delete every remaining item."""
        self.open_cart()
        while self.delete_item_buttons.count() > 0:
            current_count = self.delete_item_buttons.count()
            self.delete_item_buttons.first.click()
            expect(self.delete_item_buttons).to_have_count(current_count - 1)

    def verify_item_unavailable_state(self, expected_message: str) -> None:
        """Assert that the unavailable-item alert shows the expected message."""
        expect(self.unavailable_alert).to_be_visible()
        expect(self.unavailable_alert).to_contain_text(expected_message)