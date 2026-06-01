from dataclasses import dataclass, field
from typing import Optional
from .client import BinanceTestnetClient, BinanceAPIError
from .validators import OrderValidator, OrderParams, ValidationError
from .logging_config import setup_logger

@dataclass
class OrderResult:
    success: bool
    symbol: str
    side: str
    order_type: str
    executed_qty: float = 0.0
    avg_price: float = 0.0
    order_id: Optional[int] = None
    status: Optional[str] = None
    raw_response: dict = field(default_factory=dict)
    error_message: Optional[str] = None

class OrderManager:
    """Handles order placement logic for all order types."""

    def __init__(self, client: BinanceTestnetClient):
        self.client = client
        self.logger = setup_logger("OrderManager")

    def _parse_response(self, response: dict,
                        params: OrderParams) -> OrderResult:
        return OrderResult(
            success=True,
            order_id=response.get("orderId"),
            status=response.get("status"),
            symbol=response.get("symbol", params.symbol),
            side=response.get("side", params.side),
            order_type=response.get("type", params.order_type),
            executed_qty=float(response.get("executedQty", 0)),
            avg_price=float(response.get("avgPrice", 0)),
            raw_response=response,
        )

    def place_market_order(self, symbol: str, side: str,
                           quantity: float) -> OrderResult:
        """Place a MARKET order on Binance Futures Testnet."""
        self.logger.info(f"Placing MARKET {side} | {quantity} {symbol}")
        try:
            params = OrderValidator.validate_all(
                symbol=symbol, side=side,
                order_type="MARKET", quantity=quantity
            )
            response = self.client.place_order(
                symbol=params.symbol,
                side=params.side,
                type="MARKET",
                quantity=params.quantity
            )
            result = self._parse_response(response, params)
            self.logger.info(
                f"MARKET order success | orderId={result.order_id} "
                f"status={result.status} executedQty={result.executed_qty}"
            )
            return result
        except (ValidationError, BinanceAPIError, Exception) as e:
            self.logger.error(f"MARKET order failed: {e}")
            return OrderResult(
                success=False, symbol=symbol, side=side,
                order_type="MARKET", error_message=str(e)
            )

    def place_limit_order(self, symbol: str, side: str,
                          quantity: float, price: float) -> OrderResult:
        """Place a LIMIT GTC order on Binance Futures Testnet."""
        self.logger.info(
            f"Placing LIMIT {side} | {quantity} {symbol} @ {price}"
        )
        try:
            params = OrderValidator.validate_all(
                symbol=symbol, side=side,
                order_type="LIMIT", quantity=quantity, price=price
            )
            response = self.client.place_order(
                symbol=params.symbol,
                side=params.side,
                type="LIMIT",
                quantity=params.quantity,
                price=params.price,
                timeInForce="GTC"
            )
            result = self._parse_response(response, params)
            self.logger.info(
                f"LIMIT order success | orderId={result.order_id} "
                f"status={result.status}"
            )
            return result
        except (ValidationError, BinanceAPIError, Exception) as e:
            self.logger.error(f"LIMIT order failed: {e}")
            return OrderResult(
                success=False, symbol=symbol, side=side,
                order_type="LIMIT", error_message=str(e)
            )

    def place_stop_limit_order(self, symbol: str, side: str,
                                quantity: float, price: float,
                                stop_price: float) -> OrderResult:
        """Place a STOP_MARKET order (bonus order type)."""
        self.logger.info(
            f"Placing STOP_LIMIT {side} | {quantity} {symbol} "
            f"@ {price} stop={stop_price}"
        )
        try:
            params = OrderValidator.validate_all(
                symbol=symbol, side=side, order_type="STOP_LIMIT",
                quantity=quantity, price=price, stop_price=stop_price
            )
            response = self.client.place_order(
                symbol=params.symbol,
                side=params.side,
                type="STOP",
                quantity=params.quantity,
                price=params.price,
                stopPrice=params.stop_price,
                timeInForce="GTC"
            )
            result = self._parse_response(response, params)
            self.logger.info(
                f"STOP_LIMIT order success | orderId={result.order_id} "
                f"status={result.status}"
            )
            return result
        except (ValidationError, BinanceAPIError, Exception) as e:
            self.logger.error(f"STOP_LIMIT order failed: {e}")
            return OrderResult(
                success=False, symbol=symbol, side=side,
                order_type="STOP_LIMIT", error_message=str(e)
            )
