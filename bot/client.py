from __future__ import annotations

import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import requests

from bot.exceptions import BinanceAPIError

LOGGER = logging.getLogger(__name__)


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 15,
    ) -> None:
        self._api_key = api_key
        self._api_secret = api_secret
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self._api_key})

    def _sign(self, query_string: str) -> str:
        return hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def place_order(self, payload: dict[str, str]) -> dict:
        endpoint = "/fapi/v1/order"
        url = f"{self._base_url}{endpoint}"

        signed_payload = {
            **payload,
            "recvWindow": "5000",
            "timestamp": str(int(time.time() * 1000)),
        }
        query_string = urlencode(signed_payload)
        signed_payload["signature"] = self._sign(query_string)

        sanitized_payload = {**signed_payload, "signature": "***"}
        LOGGER.info("api_request method=POST path=%s payload=%s", endpoint, sanitized_payload)

        try:
            response = self._session.post(url, params=signed_payload, timeout=self._timeout)
            response_text = response.text
            LOGGER.info(
                "api_response method=POST path=%s status=%s body=%s",
                endpoint,
                response.status_code,
                response_text,
            )
        except requests.RequestException as exc:
            LOGGER.exception("network_error method=POST path=%s error=%s", endpoint, exc)
            raise

        if response.status_code >= 400:
            try:
                body = response.json()
                error_code = body.get("code")
                error_message = body.get("msg", response.text)
            except ValueError:
                error_code = None
                error_message = response.text
            raise BinanceAPIError(response.status_code, error_code, error_message)

        return response.json()
