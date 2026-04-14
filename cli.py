from __future__ import annotations

import argparse
import logging
import os
import sys
from pprint import pformat

import requests

from bot.client import BinanceFuturesClient
from bot.exceptions import BinanceAPIError, ValidationError
from bot.logging_config import configure_logging
from bot.orders import build_order_payload, build_order_request, parse_avg_price

LOGGER = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--order-type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_TESTNET_API_KEY"),
        help="Binance testnet API key (or set BINANCE_TESTNET_API_KEY)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_TESTNET_API_SECRET"),
        help="Binance testnet API secret (or set BINANCE_TESTNET_API_SECRET)",
    )
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures base URL",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Log file path",
    )
    return parser.parse_args()


def print_order_summary(order_payload: dict[str, str]) -> None:
    print("\nOrder Request Summary")
    print("-" * 24)
    print(pformat(order_payload))


def print_order_response(order_response: dict) -> None:
    avg_price = parse_avg_price(order_response)
    print("\nOrder Response Details")
    print("-" * 24)
    print(f"orderId: {order_response.get('orderId')}")
    print(f"status: {order_response.get('status')}")
    print(f"executedQty: {order_response.get('executedQty')}")
    print(f"avgPrice: {avg_price if avg_price is not None else 'N/A'}")


def main() -> int:
    args = parse_args()
    configure_logging(args.log_file)

    try:
        order_request = build_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        order_payload = build_order_payload(order_request)

        if not args.api_key or not args.api_secret:
            print("Failure: missing API credentials.")
            print("Provide --api-key and --api-secret or set environment variables.")
            return 1

        print_order_summary(order_payload)

        client = BinanceFuturesClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
            base_url=args.base_url,
        )
        response = client.place_order(order_payload)
        print_order_response(response)
        print("\nSuccess: order placed on Binance Futures Testnet.")
        return 0

    except ValidationError as exc:
        LOGGER.error("validation_error error=%s", exc)
        print(f"Failure: invalid input. {exc}")
        return 1
    except BinanceAPIError as exc:
        LOGGER.error("binance_api_error error=%s", exc)
        print(f"Failure: Binance API error. {exc}")
        return 1
    except requests.RequestException as exc:
        LOGGER.error("network_failure error=%s", exc)
        print(f"Failure: network error. {exc}")
        return 1
    except Exception as exc:  # pragma: no cover
        LOGGER.exception("unexpected_error error=%s", exc)
        print(f"Failure: unexpected error. {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
