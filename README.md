# SuperProcure QA Automation Assessment (Part A)

A lightweight, modular **Playwright + Python (Pytest)** test automation framework designed for maintainability, clear separation of concerns, and predictable CI execution against `automationexercise.com`.

## 1. Architecture & Folder Structure

```text
superprocure-qa-automation/
├── .github/
│   └── workflows/
│       └── playwright-ci.yml         # CI workflow supporting smoke/regression suite selection
├── config/
│   └── settings.py               # Environment & secret resolution via env vars / .env
├── data/
│   └── test_data.json            # Static test inputs and expected validation messages
├── pages/
│   ├── base_page.py              # Shared navigation, timeouts, and consent-banner handling
│   ├── auth_page.py              # Login & logout interaction module
│   ├── catalog_page.py           # Product search, detail selection, and add-to-cart module
│   └── cart_page.py              # Cart state verification and cleanup helpers
├── tests/
│   ├── conftest.py               # Pytest fixtures, browser lifecycle, and state isolation hooks
│   └── test_cart_persistence.py  # Core E2E journey & mocked unavailable-item exception test
├── .env.example                  # Template for environment variables & secret placeholders
├── pytest.ini                    # Marker definitions (smoke, regression), logging & HTML reporting config
└── requirements.txt              # Pinned framework dependencies
```

## 2. Quick Start & Suite Execution

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env

# Run fast critical-path smoke tests (PR gate)
pytest -m smoke

# Run full regression suite (including mocked exception scenarios)
pytest -m regression
```

## 3. Test Data Isolation & Repeatability

To prevent cross-run state pollution (such as leftover cart items incrementing quantities unexpectedly on repeat runs):

1. **Fresh Browser Context per Test:** Each test receives an isolated Playwright `BrowserContext` (`conftest.py`), ensuring zero leaked cookies, local storage, or session tokens between tests.
2. **Pre- and Post-Test Cart Reset (`clean_user_session`):** Before executing the journey, the fixture authenticates and clears any residual items from the user's server-side cart, and runs a teardown cleanup afterward.
3. **Deterministic Network Interception:** For the out-of-stock exception scenario, `page.route("**/view_cart", ...)` intercepts the live response and injects the unavailable-product state without mutating shared backend inventory or relying on flaky external stock changes.
4. **Production Next Step:** In an internal environment with API access, UI-based cart cleanup and user creation would be replaced by a pre-test API call (`POST /api/test/reset-user` or disposable per-worker test accounts) to cut setup latency and eliminate parallel worker collisions.

## 4. What Was Deliberately Left Out (and Why)

- **Full Site Page Coverage:** Only the modules required for the Auth → Search/Catalog → Cart journey were implemented to keep the codebase focused and readable. Next step: expand `pages/` by domain (`Checkout`, `Orders`, `Profile`) using the same `BasePage` contract.
- **Parallel Execution (`pytest-xdist`) & Account Pooling:** Parallel workers sharing a single demo account on `automationexercise.com` would collide on server-side cart state. With dedicated per-worker test accounts or API-provisioned users, `-n auto` can be enabled cleanly.
- **Allure / Observability Integrations & Retry Policies:** Configured self-contained `pytest-html` reports and kept retries disabled locally so flakiness surfaces immediately during development. In CI, `--tracing=retain-on-failure` and artifact uploads capture failure diagnostics without masking unstable tests.
- **Custom AI Self-Healing Locators:** Kept standard semantic/data-attribute locators (`data-qa`, `#id`, role/text selectors) for deterministic execution, reserving AI assistance for offline test scaffolding, locator review, and failure triage rather than runtime selector mutation.