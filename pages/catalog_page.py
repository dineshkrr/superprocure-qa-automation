"""Catalog search and add-to-cart page interactions."""

from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class CatalogPage(BasePage):
    """Encapsulate product search, selection, quantity, and cart actions."""

    def __init__(self, page: Page, base_url: str):
        """Initialize product catalog locators."""
        super().__init__(page, base_url)
        self.header_products_link = page.locator("#header a[href='/products']")
        self.header_cart_link = page.locator("#header a[href='/view_cart']")
        self.search_input = page.locator("#search_product")
        self.search_button = page.locator("#submit_search")

        self.section_title = page.locator(".features_items h2.title")
        self.product_cards = page.locator(".features_items .product-image-wrapper")
        self.quantity_input = page.locator("#quantity")
        self.add_to_cart_detail_button = page.locator("button.cart")

        self.cart_modal = page.locator("#cartModal")
        self.view_cart_modal_link = page.locator("#cartModal a[href='/view_cart']")
        self.continue_shopping_modal_button = page.locator("#cartModal button.close-modal")

    def open_products_page(self) -> None:
        """Open the products page and wait for initial product content."""
        self.open("/products")
        expect(self.search_input).to_be_visible()
        expect(self.product_cards.first).to_be_visible()

    def search_product(self, keyword: str) -> None:
        """Search for a keyword and wait for matching product cards."""
        self.open_products_page()
        self.search_input.fill(keyword)
        self.search_button.click()
        expect(self.product_cards.first).to_be_visible()

    def get_product_card(self, product_name: str):
        """Return the first product card matching the supplied name."""
        return self.product_cards.filter(has_text=product_name).first

    def add_product_from_listing(self, product_id: int, product_name: str, open_cart: bool = True) -> None:
        """Add a listed product, then open or close the cart confirmation modal."""
        card = self.get_product_card(product_name)
        expect(card).to_be_visible()
        card.locator(f".productinfo a.add-to-cart[data-product-id='{product_id}']").click()
        expect(self.cart_modal).to_be_visible()
        if open_cart:
            expect(self.view_cart_modal_link).to_be_visible()
            self.view_cart_modal_link.click()
        else:
            expect(self.continue_shopping_modal_button).to_be_visible()
            self.continue_shopping_modal_button.click()

    def select_product(self, product_name: str | None = None) -> None:
        """Open a named product or the first listed product detail page."""
        card = self.get_product_card(product_name) if product_name else self.product_cards.first
        expect(card).to_be_visible()
        card.locator("a[href^='/product_details/']").click()
        expect(self.quantity_input).to_be_visible()

    def select_first_product(self, product_name: str | None = None) -> None:
        """Backward-compatible alias for selecting a product."""
        self.select_product(product_name)

    def set_quantity_and_add_to_cart(self, quantity: int, open_cart: bool = True) -> None:
        """Set quantity, add the detail-page product, and handle the result modal."""
        modal_timeout = max(getattr(self, "timeout_ms", 15000), 20000)
        self.quantity_input.fill(str(quantity))
        self.add_to_cart_detail_button.scroll_into_view_if_needed()
        self.add_to_cart_detail_button.click()

        try:
            expect(self.cart_modal).to_be_visible(timeout=8000)
        except AssertionError:
            # Retry once in case a late ad/layout shift affected the initial click
            self.add_to_cart_detail_button.scroll_into_view_if_needed()
            self.add_to_cart_detail_button.click(force=True)
            expect(self.cart_modal).to_be_visible(timeout=modal_timeout)

        if open_cart:
            expect(self.view_cart_modal_link).to_be_visible(timeout=modal_timeout)
            self.view_cart_modal_link.click()
        else:
            expect(self.continue_shopping_modal_button).to_be_visible(timeout=modal_timeout)
            self.continue_shopping_modal_button.click()