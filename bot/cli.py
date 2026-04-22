"""Command-line interface for the trading bot."""

import click

from .exceptions import BinanceAPIError, NetworkError, TradingBotError, ValidationError
from .logging_config import get_logger, setup_logger
from .orders import OrderRequest, place_order

# Initialize logger
setup_logger(__name__)
logger = get_logger(__name__)


def print_section(title: str) -> None:
    """Print a formatted section header."""
    click.echo(f"\n{'=' * 60}")
    click.echo(f"  {title}")
    click.echo(f"{'=' * 60}")


def print_success(message: str) -> None:
    """Print a success message in green."""
    click.secho(f"✓ {message}", fg="green", bold=True)


def print_error(message: str) -> None:
    """Print an error message in red."""
    click.secho(f"✗ {message}", fg="red", bold=True)


def print_info(key: str, value: str) -> None:
    """Print an info line."""
    click.echo(f"  {key:<20}: {value}")


@click.command()
@click.option(
    "--symbol",
    required=True,
    help="Trading symbol (e.g., BTCUSDT)",
    type=str,
)
@click.option(
    "--side",
    required=True,
    help="Order side: BUY or SELL",
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
)
@click.option(
    "--type",
    required=True,
    help="Order type: MARKET or LIMIT",
    type=click.Choice(["MARKET", "LIMIT"], case_sensitive=False),
    default="MARKET",
)
@click.option(
    "--quantity",
    required=True,
    help="Order quantity",
    type=float,
)
@click.option(
    "--price",
    default=None,
    help="Order price (required for LIMIT orders)",
    type=float,
)
def place_order_cmd(
    symbol: str,
    side: str,
    type: str,
    quantity: float,
    price: float = None,
) -> None:
    """
    Place a market or limit order on Binance Futures Testnet (USDT-M).

    Example - Market Order:
        python -m bot.cli place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    Example - Limit Order:
        python -m bot.cli place-order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500
    """
    print_section("Trading Bot - Order Placement")

    try:
        # Display order request summary
        click.echo("\n📋 Order Request Summary:")
        print_info("Symbol", symbol.upper())
        print_info("Side", side.upper())
        print_info("Type", type.upper())
        print_info("Quantity", str(quantity))
        if price is not None:
            print_info("Price", str(price))

        # Ask for confirmation
        click.echo()
        if not click.confirm("Proceed with order placement?", default=True):
            print_error("Order cancelled by user")
            logger.info("Order cancelled by user")
            return

        # Create order request
        order_request = OrderRequest(
            symbol=symbol,
            side=side,
            order_type=type,
            quantity=quantity,
            price=price,
        )

        # Place order
        order_response = place_order(order_request)

        # Display order response
        print_section("Order Response")
        click.echo()
        print_info("Order ID", str(order_response.order_id))
        print_info("Status", order_response.status)
        print_info("Side", order_response.side)
        print_info("Type", order_response.type)
        print_info("Quantity", str(order_response.quantity))
        print_info("Executed Qty", str(order_response.executed_qty))
        if order_response.avg_price:
            print_info("Average Price", str(order_response.avg_price))

        click.echo()
        print_success(
            f"Order placed successfully! "
            f"Order #{order_response.order_id} - {order_response.status}"
        )

        click.echo(f"\n📝 Logs saved to: logs/trading_bot.log")

    except ValidationError as e:
        print_section("Validation Error")
        click.echo()
        print_error("Order validation failed:")
        click.echo(f"\n{str(e)}")
        logger.error(f"Validation error: {str(e)}")

    except BinanceAPIError as e:
        print_section("Binance API Error")
        click.echo()
        print_error(f"Binance returned an error (Code {e.code}):")
        click.echo(f"  {e.message}")
        logger.error(f"Binance API error: {str(e)}")

    except NetworkError as e:
        print_section("Network Error")
        click.echo()
        print_error("Failed to connect to Binance:")
        click.echo(f"  {str(e)}")
        logger.error(f"Network error: {str(e)}")

    except TradingBotError as e:
        print_section("Trading Bot Error")
        click.echo()
        print_error("An error occurred:")
        click.echo(f"  {str(e)}")
        logger.error(f"Trading bot error: {str(e)}")

    except Exception as e:
        print_section("Unexpected Error")
        click.echo()
        print_error("An unexpected error occurred:")
        click.echo(f"  {str(e)}")
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)

    click.echo(f"\n{'=' * 60}\n")


@click.group()
def main() -> None:
    """Trading Bot CLI - Place orders on Binance Futures Testnet."""
    pass


# Add commands to group
main.add_command(place_order_cmd, name="place-order")


if __name__ == "__main__":
    main()
