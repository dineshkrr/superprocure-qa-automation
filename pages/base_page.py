"""Shared browser navigation and route-handling behavior."""

from playwright.sync_api import Page, Route

BLOCKED_HOST_SNIPPETS = (
    "googlesyndication.com",
    "googletagmanager.com",
    "doubleclick.net",
    "google-analytics.com",
    "cloudflareinsights.com",
)


class BasePage:
    """Provide navigation, timeout, consent, and network helpers for page objects."""

    def __init__(self, page: Page, base_url: str, timeout_ms: int = 15000):
        """Initialize a page with its target base URL and timeout."""
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.timeout_ms = timeout_ms
        self._route_configured = False

    def _ensure_routes(self) -> None:
        """Configure one Playwright route handler for the page instance."""
        if self._route_configured:
            return

        def _handle_route(route: Route) -> None:
            url = route.request.url
            # Third-party tracking and ad domains do not contribute to test behavior.
            if any(host in url for host in BLOCKED_HOST_SNIPPETS):
                route.abort()
            else:
                route.continue_()

        self.page.route("**/*", _handle_route)
        self._route_configured = True

    def open(self, path: str = "/", timeout_ms: int | None = None) -> None:
        """Navigate to a base-relative path and handle consent if prompted."""
        self._ensure_routes()
        nav_timeout = timeout_ms or max(self.timeout_ms, 30000)
        self.page.goto(
            f"{self.base_url}{path}",
            wait_until="domcontentloaded",
            timeout=nav_timeout,
        )
        self._dismiss_consent_if_present()

    def _dismiss_consent_if_present(self) -> None:
        """Dismiss the Fast CMP consent button when it is displayed."""
        consent_btn = self.page.locator("button.fc-cta-consent")
        if consent_btn.is_visible(timeout=1500):
            consent_btn.click()