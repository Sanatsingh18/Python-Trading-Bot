class ValidationError(Exception):
    """Raised when CLI or order input fails validation."""


class BinanceAPIError(Exception):
    """Raised when Binance API returns a non-successful response."""

    def __init__(self, status_code: int, error_code: int | None, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        detail = f"status={status_code}"
        if error_code is not None:
            detail += f", code={error_code}"
        detail += f", message={message}"
        super().__init__(detail)
