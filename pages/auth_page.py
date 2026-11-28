"""Authentication page interactions."""

from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class AuthPage(BasePage):
    """Encapsulate login and logout actions and assertions."""

    def __init__(self, page: Page, base_url: str):
        """Initialize authentication locators."""
        super().__init__(page, base_url)
        login_form = page.locator(".login-form")

        self.login_link = page.locator("#header a[href='/login']")
        self.login_email_input = login_form.locator("input[data-qa='login-email']")
        self.login_password_input = login_form.locator("input[data-qa='login-password']")
        self.login_button = login_form.locator("button[data-qa='login-button']")

        self.logged_in_banner = page.locator("#header a:has-text('Logged in as')")
        self.logout_link = page.locator("#header a[href='/logout']")
        self.delete_account_link = page.locator("#header a[href='/delete_account']")

    def open_login_page(self) -> None:
        """Open the login page and wait for the login form."""
        self.open("/login")
        expect(self.login_email_input).to_be_visible()

    def login(self, email: str, password: str) -> None:
        """Sign in and verify that the logged-in banner appears."""
        self.open_login_page()
        self.login_email_input.fill(email)
        self.login_password_input.fill(password)
        self.login_button.click()
        expect(self.logged_in_banner).to_be_visible()

    def logout(self) -> None:
        """Sign out and verify the user-facing login state."""
        self.logout_link.click()
        expect(self.logged_in_banner).to_be_hidden()
        expect(self.login_link).to_be_visible()