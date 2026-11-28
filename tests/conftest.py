"""Pytest fixtures for browser lifecycle, test data, and session cleanup."""

import json
from pathlib import Path
import pytest
from playwright.sync_api import Browser, Page

from config.settings import get_config, Config
from pages.auth_page import AuthPage
from pages.catalog_page import CatalogPage
from pages.cart_page import CartPage

@pytest.fixture(scope="session")
def config() -> Config:
    """Load environment configuration once for the test session."""
    return get_config()

@pytest.fixture(scope="session")
def test_data() -> dict:
    """Load shared test inputs and expected messages from JSON."""
    data_path = Path(__file__).resolve().parent.parent / "data" / "test_data.json"
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)

@pytest.fixture()
def page(browser: Browser, config: Config) -> Page:
    """Create an isolated browser context and page for each test."""
    context = browser.new_context(viewport={"width": 1366, "height": 768})
    pg = context.new_page()
    pg.set_default_timeout(config.timeout_ms)
    yield pg
    context.close()

@pytest.fixture()
def auth_page(page: Page, config: Config) -> AuthPage:
    """Provide an authentication page object."""
    return AuthPage(page, config.base_url)

@pytest.fixture()
def catalog_page(page: Page, config: Config) -> CatalogPage:
    """Provide a catalog page object."""
    return CatalogPage(page, config.base_url)

@pytest.fixture()
def cart_page(page: Page, config: Config) -> CartPage:
    """Provide a cart page object."""
    return CartPage(page, config.base_url)

@pytest.fixture()
def clean_user_session(auth_page: AuthPage, cart_page: CartPage, config: Config):
    """Authenticate and reset cart state before and after each test."""
    auth_page.login(config.user_email, config.user_password)
    cart_page.clear_cart_if_not_empty()
    yield
    try:
        auth_page.login(config.user_email, config.user_password)
        cart_page.clear_cart_if_not_empty()
    except Exception:
        pass
