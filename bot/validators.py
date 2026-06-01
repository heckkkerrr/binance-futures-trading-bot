from dataclasses import dataclass
from typing import Optional

class ValidationError(Exception):
    pass

@dataclass
class OrderParams:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None

class OrderValidator:
    VALID_SIDES = {"BUY", "SELL"}
    VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

    @staticmethod
    def validate_symbol(symbol: str) -> str:
        if not symbol or not isinstance(symbol, str):
            raise ValidationError("Symbol must be a non-empty string.")
        symbol = symbol.upper().strip()
        if len(symbol) < 5:
            raise ValidationError(f"Symbol '{symbol}' too short. Example: BTCUSDT")
        if not any(symbol.endswith(s) for s in ["USDT", "BUSD", "BTC"]):
            raise ValidationError(f"Symbol must end with USDT, BUSD, or BTC. Got: {symbol}")
        return symbol

    @staticmethod
    def validate_side(side: str) -> str:
        side = side.upper().strip()
        if side not in OrderValidator.VALID_SIDES:
            raise ValidationError(f"Side must be BUY or SELL. Got: {side}")
        return side

    @staticmethod
    def validate_order_type(order_type: str) -> str:
        order_type = order_type.upper().strip()
        if order_type not in OrderValidator.VALID_ORDER_TYPES:
            raise ValidationError(f"Order type must be MARKET, LIMIT, or STOP_LIMIT. Got: {order_type}")
        return order_type

    @staticmethod
    def validate_quantity(quantity) -> float:
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValidationError(f"Quantity must be a number. Got: {quantity}")
        if qty <= 0:
            raise ValidationError(f"Quantity must be positive. Got: {qty}")
        return qty

    @staticmethod
    def validate_price(price, order_type: str) -> Optional[float]:
        if order_type == "MARKET":
            return None
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a number. Got: {price}")
        if p <= 0:
            raise ValidationError(f"Price must be positive. Got: {p}")
        return p

    @staticmethod
    def validate_stop_price(stop_price, order_type: str) -> Optional[float]:
        if order_type != "STOP_LIMIT":
            return None
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_LIMIT orders.")
        try:
            sp = float(stop_price)
        except (ValueError, TypeError):
            raise ValidationError(f"Stop price must be a number. Got: {stop_price}")
        if sp <= 0:
            raise ValidationError(f"Stop price must be positive. Got: {sp}")
        return sp

    @classmethod
    def validate_all(cls, symbol, side, order_type, quantity,
                     price=None, stop_price=None) -> OrderParams:
        errors = []
        results = {}
        for field, fn, args in [
            ("symbol",     cls.validate_symbol,     (symbol,)),
            ("side",       cls.validate_side,        (side,)),
            ("order_type", cls.validate_order_type,  (order_type,)),
            ("quantity",   cls.validate_quantity,    (quantity,)),
        ]:
            try:
                results[field] = fn(*args)
            except ValidationError as e:
                errors.append(str(e))

        ot = results.get("order_type", order_type)
        for field, fn, args in [
            ("price",      cls.validate_price,      (price, ot)),
            ("stop_price", cls.validate_stop_price, (stop_price, ot)),
        ]:
            try:
                results[field] = fn(*args)
            except ValidationError as e:
                errors.append(str(e))

        if errors:
            raise ValidationError("\\n".join(errors))

        return OrderParams(
            symbol=results["symbol"],
            side=results["side"],
            order_type=results["order_type"],
            quantity=results["quantity"],
            price=results.get("price"),
            stop_price=results.get("stop_price"),
        )
