"""Configuration management for the trading bot."""

import os
from pathlib import Path

from dotenv import load_dotenv

from .exceptions import ConfigurationError


class Config:
    """Configuration container for the trading bot."""

    def __init__(self):
        """Initialize configuration from environment variables."""
        # Load .env file from project root
        env_file = Path(__file__).parent.parent / ".env"
        if env_file.exists():
            load_dotenv(env_file)

        # API Credentials
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        # Validate credentials
        if not self.api_key or not self.api_secret:
            raise ConfigurationError(
                "Missing BINANCE_API_KEY or BINANCE_API_SECRET in .env file"
            )

        # API Configuration
        self.base_url = os.getenv(
            "BINANCE_BASE_URL", "https://testnet.binancefuture.com"
        )
        self.timeout = int(os.getenv("REQUEST_TIMEOUT", "10"))
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

    def __repr__(self) -> str:
        """String representation (without sensitive data)."""
        return (
            f"Config(base_url={self.base_url}, api_key={'*' * 8}, "
            f"api_secret={'*' * 8})"
        )


# Global config instance
config = Config()
