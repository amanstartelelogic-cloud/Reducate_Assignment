"""Custom exception classes for the trading bot."""


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""

    pass


class ValidationError(TradingBotError):
    """Raised when input validation fails."""

    pass


class BinanceAPIError(TradingBotError):
    """Raised when Binance API returns an error."""

    def __init__(self, code: int, message: str, response: dict | None = None):
        self.code = code
        self.message = message
        self.response = response or {}
        super().__init__(f"Binance API Error {code}: {message}")


class NetworkError(TradingBotError):
    """Raised when network request fails."""

    pass


class OrderExecutionError(TradingBotError):
    """Raised when order execution fails."""

    pass


class ConfigurationError(TradingBotError):
    """Raised when configuration is invalid or missing."""

    pass
