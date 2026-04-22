"""Binance Futures Testnet API client."""

import hashlib
import hmac
import json
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .config import config
from .exceptions import BinanceAPIError, NetworkError
from .logging_config import get_logger, setup_logger

# Initialize logger
setup_logger(__name__)
logger = get_logger(__name__)


class BinanceClient:
    """Client for interacting with Binance Futures Testnet API."""

    def __init__(self, api_key: str = "", api_secret: str = "", base_url: str = ""):
        """
        Initialize Binance client.

        Args:
            api_key: Binance API key (uses config if not provided)
            api_secret: Binance API secret (uses config if not provided)
            base_url: Base URL for API (uses config if not provided)
        """
        self.api_key = api_key or config.api_key
        self.api_secret = api_secret or config.api_secret
        self.base_url = base_url or config.base_url
        self.timeout = config.timeout

        logger.info(f"BinanceClient initialized with base_url: {self.base_url}")

    def _generate_signature(self, query_string: str) -> str:
        """
        Generate HMAC-SHA256 signature for request.

        Args:
            query_string: Query string to sign

        Returns:
            Signature string
        """
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.

        Args:
            method: HTTP method (GET, POST)
            endpoint: API endpoint (e.g., "/fapi/v1/order")
            params: Query parameters
            signed: Whether request requires signature

        Returns:
            JSON response as dictionary

        Raises:
            NetworkError: If request fails
            BinanceAPIError: If Binance returns an error
        """
        params = params or {}

        # Add timestamp for signed requests
        if signed:
            params["timestamp"] = int(time.time() * 1000)

        # Build query string
        query_string = urlencode(params)

        # Add signature if required
        if signed:
            signature = self._generate_signature(query_string)
            query_string += f"&signature={signature}"

        # Build full URL
        url = f"{self.base_url}{endpoint}?{query_string}"

        # Log request
        logger.debug(
            f"API Request: {method} {endpoint}\n  Params: {json.dumps(params, indent=2)}"
        )

        try:
            headers = {"X-MBX-APIKEY": self.api_key}

            if method.upper() == "GET":
                response = requests.get(
                    url, headers=headers, timeout=self.timeout
                )
            elif method.upper() == "POST":
                response = requests.post(
                    url, headers=headers, timeout=self.timeout
                )
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            # Log response status
            logger.debug(f"API Response Status: {response.status_code}")

            # Handle errors
            if response.status_code != 200:
                try:
                    error_data = response.json()
                    error_code = error_data.get("code", response.status_code)
                    error_msg = error_data.get("msg", "Unknown error")
                except json.JSONDecodeError:
                    error_code = response.status_code
                    error_msg = response.text

                logger.error(
                    f"API Error {error_code}: {error_msg}\n  Response: {response.text}"
                )
                raise BinanceAPIError(error_code, error_msg, response.json() if response.text else {})

            response_data = response.json()
            logger.debug(f"API Response Data: {json.dumps(response_data, indent=2)}")

            return response_data

        except requests.exceptions.Timeout:
            error_msg = f"Request timeout (>{self.timeout}s)"
            logger.error(f"Timeout Error: {error_msg}")
            raise NetworkError(error_msg)

        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection error: {str(e)}"
            logger.error(f"Connection Error: {error_msg}")
            raise NetworkError(error_msg)

        except requests.exceptions.RequestException as e:
            error_msg = f"Request error: {str(e)}"
            logger.error(f"Request Error: {error_msg}")
            raise NetworkError(error_msg)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures.

        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Price (required for LIMIT orders)

        Returns:
            Order response dictionary with orderId, status, etc.

        Raises:
            BinanceAPIError: If Binance API returns error
            NetworkError: If network request fails
        """
        params: Dict[str, Any] = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }

        # Add price for limit orders
        if order_type.upper() == "LIMIT":
            if price is None:
                raise ValueError("Price required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good till canceled

        logger.info(
            f"Placing {order_type.upper()} {side.upper()} order: "
            f"{quantity} {symbol} @ {price or 'market price'}"
        )

        response = self._request("POST", "/fapi/v1/order", params, signed=True)

        logger.info(
            f"Order placed successfully: orderId={response.get('orderId')}, "
            f"status={response.get('status')}"
        )

        return response

    def get_order_status(
        self, symbol: str, order_id: int
    ) -> Dict[str, Any]:
        """
        Get order status from Binance.

        Args:
            symbol: Trading pair
            order_id: Order ID

        Returns:
            Order details dictionary

        Raises:
            BinanceAPIError: If Binance API returns error
            NetworkError: If network request fails
        """
        params = {
            "symbol": symbol.upper(),
            "orderId": order_id,
        }

        logger.info(f"Fetching order status: {symbol} orderId={order_id}")

        response = self._request("GET", "/fapi/v1/order", params, signed=True)

        return response
