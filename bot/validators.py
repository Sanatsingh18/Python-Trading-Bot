from __future__ import annotations

from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError

ALLOWED_SIDES = {"BUY", "SELL"}
ALLOWED_ORDER_TYPES = {"MARKET", "LIMIT"}


def validate_symbol(symbol: str) -> str:
    symbol_clean = symbol.strip().upper()
    if not symbol_clean:
        raise ValidationError("symbol is required")
    if not symbol_clean.endswith("USDT"):
        raise ValidationError("symbol must be a USDT-margined pair (example: BTCUSDT)")
    if len(symbol_clean) < 6:
        raise ValidationError("symbol appears invalid")
    return symbol_clean


def validate_side(side: str) -> str:
    side_clean = side.strip().upper()
    if side_clean not in ALLOWED_SIDES:
        raise ValidationError(f"side must be one of: {', '.join(sorted(ALLOWED_SIDES))}")
    return side_clean


def validate_order_type(order_type: str) -> str:
    order_type_clean = order_type.strip().upper()
    if order_type_clean not in ALLOWED_ORDER_TYPES:
        raise ValidationError(
            f"order type must be one of: {', '.join(sorted(ALLOWED_ORDER_TYPES))}"
        )
    return order_type_clean


def _parse_positive_decimal(raw_value: str, field_name: str) -> str:
    try:
        value = Decimal(str(raw_value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be numeric") from exc

    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0")

    normalized = format(value.normalize(), "f")
    if "." in normalized:
        normalized = normalized.rstrip("0").rstrip(".")
    return normalized


def validate_quantity(quantity: str) -> str:
    return _parse_positive_decimal(quantity, "quantity")


def validate_price(price: str | None, order_type: str) -> str | None:
    if order_type == "MARKET":
        return None
    if price is None:
        raise ValidationError("price is required for LIMIT orders")
    return _parse_positive_decimal(price, "price")
