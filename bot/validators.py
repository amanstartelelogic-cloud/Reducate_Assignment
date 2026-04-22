"""Input validation functions for the trading bot."""

from typing import Tuple

from .exceptions import ValidationError


def validate_symbol(symbol: str) -> Tuple[bool, str | None]:
    """
    Validate trading symbol format.

    Args:
        symbol: Trading symbol (e.g., BTCUSDT)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not symbol:
        return False, "Symbol cannot be empty"

    symbol = symbol.upper()

    if len(symbol) < 5:
        return False, "Symbol must be at least 5 characters (e.g., BTCUSDT)"

    if not symbol.endswith(("USDT", "BUSD", "USD")):
        return False, "Symbol must end with USDT, BUSD, or USD"

    # Check if it's alphanumeric
    if not symbol.isalnum():
        return False, "Symbol must contain only alphanumeric characters"

    return True, None


def validate_side(side: str) -> Tuple[bool, str | None]:
    """
    Validate order side (BUY/SELL).

    Args:
        side: Order side

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not side:
        return False, "Side cannot be empty"

    side_upper = side.upper()
    if side_upper not in ("BUY", "SELL"):
        return False, f"Side must be BUY or SELL, got {side}"

    return True, None


def validate_order_type(order_type: str) -> Tuple[bool, str | None]:
    """
    Validate order type (MARKET/LIMIT).

    Args:
        order_type: Order type

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not order_type:
        return False, "Order type cannot be empty"

    type_upper = order_type.upper()
    if type_upper not in ("MARKET", "LIMIT"):
        return False, f"Order type must be MARKET or LIMIT, got {order_type}"

    return True, None


def validate_quantity(quantity: float) -> Tuple[bool, str | None]:
    """
    Validate order quantity.

    Args:
        quantity: Order quantity

    Returns:
        Tuple of (is_valid, error_message)
    """
    if quantity is None:
        return False, "Quantity cannot be empty"

    try:
        qty_float = float(quantity)
    except (ValueError, TypeError):
        return False, f"Quantity must be a valid number, got {quantity}"

    if qty_float <= 0:
        return False, "Quantity must be greater than 0"

    return True, None


def validate_price(price: float | None, order_type: str) -> Tuple[bool, str | None]:
    """
    Validate order price.

    Args:
        price: Order price (required for LIMIT orders)
        order_type: Order type to determine if price is required

    Returns:
        Tuple of (is_valid, error_message)
    """
    order_type_upper = order_type.upper() if order_type else ""

    if order_type_upper == "LIMIT":
        if price is None:
            return False, "Price is required for LIMIT orders"

        try:
            price_float = float(price)
        except (ValueError, TypeError):
            return False, f"Price must be a valid number, got {price}"

        if price_float <= 0:
            return False, "Price must be greater than 0"

    elif order_type_upper == "MARKET":
        # Price is not used for market orders but can be ignored if provided
        pass

    return True, None


def validate_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> None:
    """
    Validate all order request parameters. Raises ValidationError if invalid.

    Args:
        symbol: Trading symbol
        side: Order side
        order_type: Order type
        quantity: Order quantity
        price: Order price (required for LIMIT)

    Raises:
        ValidationError: If any validation fails
    """
    errors = []

    valid, error = validate_symbol(symbol)
    if not valid:
        errors.append(error)

    valid, error = validate_side(side)
    if not valid:
        errors.append(error)

    valid, error = validate_order_type(order_type)
    if not valid:
        errors.append(error)

    valid, error = validate_quantity(quantity)
    if not valid:
        errors.append(error)

    valid, error = validate_price(price, order_type)
    if not valid:
        errors.append(error)

    if errors:
        raise ValidationError("\n".join(f"  ✗ {e}" for e in errors))
