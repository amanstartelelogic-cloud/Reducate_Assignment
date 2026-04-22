"""Order models and placement logic."""

from dataclasses import dataclass
from typing import Any, Optional

from .client import BinanceClient
from .exceptions import OrderExecutionError
from .logging_config import get_logger, setup_logger
from .validators import validate_order_request

# Initialize logger
setup_logger(__name__)
logger = get_logger(__name__)


@dataclass
class OrderRequest:
    """Order request parameters."""

    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None

    def validate(self) -> None:
        """Validate all order parameters."""
        validate_order_request(
            self.symbol,
            self.side,
            self.order_type,
            self.quantity,
            self.price,
        )

    def __str__(self) -> str:
        """String representation of order request."""
        price_str = f" @ {self.price}" if self.price else ""
        return (
            f"{self.side} {self.quantity} {self.symbol} "
            f"({self.order_type}){price_str}"
        )


@dataclass
class OrderResponse:
    """Order response from Binance."""

    order_id: int
    symbol: str
    status: str
    side: str
    type: str
    quantity: float
    executed_qty: float
    avg_price: Optional[float] = None
    create_time: Optional[int] = None
    update_time: Optional[int] = None
    raw_response: Optional[dict] = None

    @classmethod
    def from_binance_response(cls, response: dict) -> "OrderResponse":
        """
        Create OrderResponse from Binance API response.

        Args:
            response: Raw response dictionary from Binance

        Returns:
            OrderResponse instance
        """
        return cls(
            order_id=response.get("orderId"),
            symbol=response.get("symbol"),
            status=response.get("status"),
            side=response.get("side"),
            type=response.get("type"),
            quantity=float(response.get("origQty", 0)),
            executed_qty=float(response.get("executedQty", 0)),
            avg_price=float(response.get("avgPrice", 0)) or None,
            create_time=response.get("time"),
            update_time=response.get("updateTime"),
            raw_response=response,
        )

    def __str__(self) -> str:
        """String representation of order response."""
        avg_price_str = f" | Avg Price: {self.avg_price}" if self.avg_price else ""
        return (
            f"Order #{self.order_id}: {self.status} | "
            f"Executed: {self.executed_qty}/{self.quantity} {self.symbol}"
            f"{avg_price_str}"
        )


def place_order(
    order_request: OrderRequest,
    client: Optional[BinanceClient] = None,
) -> OrderResponse:
    """
    Place an order on Binance Futures Testnet.

    Args:
        order_request: OrderRequest instance with order details
        client: BinanceClient instance (creates new if not provided)

    Returns:
        OrderResponse with order details

    Raises:
        ValidationError: If order parameters are invalid
        BinanceAPIError: If Binance API returns error
        NetworkError: If network request fails
        OrderExecutionError: If order execution fails
    """
    # Validate order
    logger.info(f"Validating order: {order_request}")
    order_request.validate()
    logger.info("Order validation passed")

    # Create client if not provided
    if client is None:
        client = BinanceClient()

    # Place order
    try:
        logger.info(f"Sending order to Binance: {order_request}")
        response = client.place_order(
            symbol=order_request.symbol,
            side=order_request.side,
            order_type=order_request.order_type,
            quantity=order_request.quantity,
            price=order_request.price,
        )

        # Convert to OrderResponse
        order_response = OrderResponse.from_binance_response(response)
        logger.info(f"Order placed successfully: {order_response}")

        return order_response

    except Exception as e:
        logger.error(f"Order placement failed: {str(e)}", exc_info=True)
        if isinstance(e, (OrderExecutionError, Exception)):
            raise
        raise OrderExecutionError(f"Failed to place order: {str(e)}")
