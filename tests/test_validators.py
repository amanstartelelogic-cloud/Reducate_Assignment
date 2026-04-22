"""Tests for validators module."""

import pytest

from bot.exceptions import ValidationError
from bot.validators import (
    validate_order_request,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


class TestValidateSymbol:
    """Tests for symbol validation."""

    def test_valid_symbol(self) -> None:
        """Test valid symbol."""
        valid, error = validate_symbol("BTCUSDT")
        assert valid is True
        assert error is None

    def test_valid_symbol_case_insensitive(self) -> None:
        """Test symbol is case insensitive."""
        valid, error = validate_symbol("btcusdt")
        assert valid is True
        assert error is None

    def test_empty_symbol(self) -> None:
        """Test empty symbol."""
        valid, error = validate_symbol("")
        assert valid is False
        assert error is not None

    def test_symbol_too_short(self) -> None:
        """Test symbol too short."""
        valid, error = validate_symbol("BTC")
        assert valid is False
        assert error is not None

    def test_invalid_symbol_ending(self) -> None:
        """Test invalid symbol ending."""
        valid, error = validate_symbol("BTCUSD2")
        assert valid is False
        assert error is not None


class TestValidateSide:
    """Tests for side validation."""

    def test_valid_buy(self) -> None:
        """Test valid BUY side."""
        valid, error = validate_side("BUY")
        assert valid is True
        assert error is None

    def test_valid_sell(self) -> None:
        """Test valid SELL side."""
        valid, error = validate_side("SELL")
        assert valid is True
        assert error is None

    def test_case_insensitive(self) -> None:
        """Test side is case insensitive."""
        valid, error = validate_side("buy")
        assert valid is True
        assert error is None

    def test_invalid_side(self) -> None:
        """Test invalid side."""
        valid, error = validate_side("HOLD")
        assert valid is False
        assert error is not None


class TestValidateOrderType:
    """Tests for order type validation."""

    def test_valid_market(self) -> None:
        """Test valid MARKET type."""
        valid, error = validate_order_type("MARKET")
        assert valid is True
        assert error is None

    def test_valid_limit(self) -> None:
        """Test valid LIMIT type."""
        valid, error = validate_order_type("LIMIT")
        assert valid is True
        assert error is None

    def test_invalid_type(self) -> None:
        """Test invalid order type."""
        valid, error = validate_order_type("STOP")
        assert valid is False
        assert error is not None


class TestValidateQuantity:
    """Tests for quantity validation."""

    def test_valid_quantity(self) -> None:
        """Test valid quantity."""
        valid, error = validate_quantity(1.5)
        assert valid is True
        assert error is None

    def test_zero_quantity(self) -> None:
        """Test zero quantity."""
        valid, error = validate_quantity(0)
        assert valid is False
        assert error is not None

    def test_negative_quantity(self) -> None:
        """Test negative quantity."""
        valid, error = validate_quantity(-1)
        assert valid is False
        assert error is not None

    def test_string_quantity(self) -> None:
        """Test quantity as string (should convert)."""
        valid, error = validate_quantity("1.5")
        assert valid is True
        assert error is None


class TestValidatePrice:
    """Tests for price validation."""

    def test_limit_order_with_price(self) -> None:
        """Test limit order with valid price."""
        valid, error = validate_price(100.50, "LIMIT")
        assert valid is True
        assert error is None

    def test_limit_order_without_price(self) -> None:
        """Test limit order without price."""
        valid, error = validate_price(None, "LIMIT")
        assert valid is False
        assert error is not None

    def test_market_order_ignores_price(self) -> None:
        """Test market order ignores price."""
        valid, error = validate_price(None, "MARKET")
        assert valid is True
        assert error is None

    def test_invalid_price_value(self) -> None:
        """Test invalid price value."""
        valid, error = validate_price("invalid", "LIMIT")
        assert valid is False
        assert error is not None


class TestValidateOrderRequest:
    """Tests for full order request validation."""

    def test_valid_market_order(self) -> None:
        """Test valid market order."""
        # Should not raise
        validate_order_request(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=1.0,
        )

    def test_valid_limit_order(self) -> None:
        """Test valid limit order."""
        # Should not raise
        validate_order_request(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=0.5,
            price=2000.0,
        )

    def test_invalid_symbol_raises(self) -> None:
        """Test invalid symbol raises error."""
        with pytest.raises(ValidationError):
            validate_order_request(
                symbol="INVALID",
                side="BUY",
                order_type="MARKET",
                quantity=1.0,
            )

    def test_missing_price_raises(self) -> None:
        """Test missing price for limit order raises error."""
        with pytest.raises(ValidationError):
            validate_order_request(
                symbol="BTCUSDT",
                side="BUY",
                order_type="LIMIT",
                quantity=1.0,
                price=None,
            )
