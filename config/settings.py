"""Resolve runtime configuration from environment variables."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

ENVIRONMENTS = {
    "qa": "https://automationexercise.com",
    "staging": "https://automationexercise.com",  # Placeholder for staging URL
}

@dataclass(frozen=True)
class Config:
    """Immutable test environment and browser configuration."""

    env: str
    base_url: str
    user_email: str
    user_password: str
    headless: bool
    timeout_ms: int = 15000

def get_config() -> Config:
    """Build configuration using environment overrides and QA defaults."""
    env = os.getenv("ENV", "qa").lower()
    base_url = os.getenv("BASE_URL") or ENVIRONMENTS.get(env, ENVIRONMENTS["qa"])
    return Config(
        env=env,
        base_url=base_url,
        user_email=os.getenv("TEST_USER_EMAIL", "qa.lead.demo@example.com"),
        user_password=os.getenv("TEST_USER_PASSWORD", "DemoPass@123"),
        headless=os.getenv("HEADLESS", "true").lower() == "true",
    )
