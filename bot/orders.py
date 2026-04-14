from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


@dataclass(slots=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None


def build_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> OrderRequest:
    order_type_clean = validate_order_type(order_type)
    return OrderRequest(
        symbol=validate_symbol(symbol),
        side=validate_side(side),
        order_type=order_type_clean,
        quantity=validate_quantity(quantity),
        price=validate_price(price, order_type_clean),
    )


def build_order_payload(order: OrderRequest) -> dict[str, str]:
    payload = {
        "symbol": order.symbol,
        "side": order.side,
        "type": order.order_type,
        "quantity": order.quantity,
    }
    if order.order_type == "LIMIT":
        payload["price"] = order.price or ""
        payload["timeInForce"] = "GTC"
    return payload


def parse_avg_price(order_response: dict[str, Any]) -> str | None:
    avg_price = order_response.get("avgPrice")
    if avg_price and avg_price not in {"0", "0.0"}:
        return str(avg_price)

    executed_qty = order_response.get("executedQty")
    cum_quote = order_response.get("cumQuote")
    if executed_qty is None or cum_quote is None:
        return None

    try:
        executed_qty_decimal = Decimal(str(executed_qty))
        cum_quote_decimal = Decimal(str(cum_quote))
    except (InvalidOperation, ValueError):
        return None

    if executed_qty_decimal <= 0:
        return None

    return format(cum_quote_decimal / executed_qty_decimal, ".8f")
