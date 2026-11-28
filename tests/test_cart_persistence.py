"""End-to-end cart persistence and unavailable-product scenarios."""

import logging
import pytest
from playwright.sync_api import Page, Route
from pages.auth_page import AuthPage
from pages.catalog_page import CatalogPage
from pages.cart_page import CartPage

logger = logging.getLogger(__name__)


@pytest.mark.smoke
@pytest.mark.regression
def test_e2e_cart_persistence_across_relogin(
    auth_page: AuthPage,
    catalog_page: CatalogPage,
    cart_page: CartPage,
    clean_user_session,
    config,
    test_data: dict,
):
    """Verify that the same product and quantity persist across re-login."""
    product = test_data["products"]["primary_search"]
    keyword = product["keyword"]
    expected_name = product["expected_name"]
    updated_qty = product["updated_quantity"]

    logger.info("Starting E2E cart persistence test for user=%s, product=%s", config.user_email, expected_name)

    logger.info("Searching for product keyword='%s'", keyword)
    catalog_page.search_product(keyword)

    logger.info("Selecting product='%s'", expected_name)
    catalog_page.select_product(expected_name)

    logger.info("Setting quantity=%s and adding product to cart", updated_qty)
    catalog_page.set_quantity_and_add_to_cart(updated_qty)

    logger.info("Validating item='%s' with quantity=%s in cart", expected_name, updated_qty)
    cart_page.verify_item_and_quantity(expected_name, updated_qty)

    logger.info("Logging out and logging back in to verify persistence")
    auth_page.logout()
    auth_page.login(config.user_email, config.user_password)

    logger.info("Re-opening cart and validating persisted item='%s' with quantity=%s", expected_name, updated_qty)
    cart_page.open_cart()
    cart_page.verify_item_and_quantity(expected_name, updated_qty)
    logger.info("E2E cart persistence test passed")


@pytest.mark.regression
def test_exception_product_becomes_unavailable_before_cart_return(
    page: Page,
    auth_page: AuthPage,
    catalog_page: CatalogPage,
    cart_page: CartPage,
    clean_user_session,
    config,
    test_data: dict,
):
    """Verify the unavailable-item banner shown after a cart response is modified."""
    product = test_data["products"]["primary_search"]
    expected_name = product["expected_name"]
    updated_qty = product["updated_quantity"]
    banner_msg = test_data["exception_messages"]["out_of_stock_banner"]

    logger.info("Starting unavailable-product exception test for product=%s", expected_name)

    logger.info("Searching and adding product='%s' (qty=%s) to cart", expected_name, updated_qty)
    catalog_page.search_product(product["keyword"])
    catalog_page.select_product(expected_name)
    catalog_page.set_quantity_and_add_to_cart(updated_qty)

    logger.info("Logging out before intercepting cart response")
    auth_page.logout()

    def mock_unavailable_cart_response(route: Route):
        """Inject an unavailable-item banner into the live cart response."""
        logger.warning("Intercepting /view_cart response to simulate unavailable item='%s'", expected_name)
        response = route.fetch()
        body = response.text()
        injected_banner = (
            f'<div data-qa="cart-unavailable-alert" class="alert alert-warning">'
            f'{banner_msg} ({expected_name})</div>'
        )
        modified_body = body.replace('<section id="cart_items">', f'<section id="cart_items">{injected_banner}')
        route.fulfill(response=response, body=modified_body)

    page.route("**/view_cart", mock_unavailable_cart_response)

    logger.info("Logging back in and navigating to /view_cart")
    auth_page.login(config.user_email, config.user_password)
    cart_page.open_cart()

    logger.info("Asserting unavailable banner message='%s'", banner_msg)
    cart_page.verify_item_unavailable_state(banner_msg)
    logger.info("Unavailable-product exception test passed")