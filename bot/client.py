import hashlib
import hmac
import time
import os
import requests
from typing import Any, Optional
from urllib.parse import urlencode
from dotenv import load_dotenv
from .logging_config import setup_logger

class BinanceAPIError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")

class BinanceTestnetClient:
    """Client wrapper for Binance USDT-M Futures Testnet REST API."""
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("BINANCE_TESTNET_API_KEY", "")
        self.api_secret = os.getenv("BINANCE_TESTNET_API_SECRET", "")
        self.logger = setup_logger("BinanceClient")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
        })
        if not self.api_key or not self.api_secret:
            self.logger.warning("API key/secret not set. Load from .env file.")

    def _sign(self, params: dict) -> dict:
        """Add timestamp and HMAC SHA256 signature."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str,
                 params: Optional[dict] = None, signed: bool = True) -> Any:
        """Make authenticated HTTP request with full logging."""
        params = params or {}
        if signed:
            params = self._sign(params)

        url = f"{self.BASE_URL}{endpoint}"
        safe_params = {k: v for k, v in params.items()
                       if k not in ("signature", "timestamp")}
        self.logger.info(f"{method} {endpoint} | params: {safe_params}")

        try:
            response = self.session.request(
                method, url,
                params=params if method == "GET" else None,
                data=params if method == "POST" else None,
                timeout=10
            )
            self.logger.debug(f"Response [{response.status_code}]: {response.text[:500]}")
            data = response.json()
            if isinstance(data, dict) and "code" in data and data["code"] != 200:
                raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))
            response.raise_for_status()
            return data
        except BinanceAPIError:
            raise
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"Connection error: {e}")
            raise
        except requests.exceptions.Timeout:
            self.logger.error("Request timed out after 10s")
            raise
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"HTTP error: {e}")
            raise
        except ValueError as e:
            self.logger.error(f"JSON decode error: {e}")
            raise

    def get_account_info(self) -> dict:
        """Fetch futures account balance and positions."""
        return self._request("GET", "/fapi/v2/account")

    def get_exchange_info(self, symbol: Optional[str] = None) -> dict:
        """Get symbol trading rules."""
        params = {"symbol": symbol} if symbol else {}
        return self._request("GET", "/fapi/v1/exchangeInfo",
                              params=params, signed=False)

    def place_order(self, **params) -> dict:
        """Place a futures order."""
        self.logger.info(f"Placing order: {params}")
        result = self._request("POST", "/fapi/v1/order", params=params)
        self.logger.info(f"Order placed: orderId={result.get('orderId')} "
                         f"status={result.get('status')}")
        return result

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """Fetch open orders."""
        params = {"symbol": symbol} if symbol else {}
        return self._request("GET", "/fapi/v1/openOrders", params=params)

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        """Cancel an open order."""
        return self._request("DELETE", "/fapi/v1/order",
                             params={"symbol": symbol, "orderId": order_id})
