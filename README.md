# Binance Futures Testnet Trading Bot (Python)

A simplified Python CLI bot for placing **MARKET** and **LIMIT** orders on Binance Futures Testnet (USDT-M).

## Features

- Python 3.x CLI app using `argparse`
- Places Binance Futures Testnet orders at `https://testnet.binancefuture.com`
- Supports:
  - sides: `BUY`, `SELL`
  - order types: `MARKET`, `LIMIT`
- Input validation for symbol/side/type/quantity/price
- Clear CLI output:
  - order request summary
  - response details (`orderId`, `status`, `executedQty`, `avgPrice`)
  - success/failure message
- Structured code with separate layers:
  - API client layer (`bot/client.py`)
  - order/validation layer (`bot/orders.py`, `bot/validators.py`)
  - CLI layer (`cli.py`)
- Logging to file for API requests, responses, and errors
- Exception handling for validation, API, and network failures

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    market_order_example.log
    limit_order_example.log
  .env.example
  cli.py
  README.md
  requirements.txt
```

## Setup

1. Create and activate a virtual environment.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
pip install -r requirements.txt
```

3. Set testnet credentials.

```powershell
$env:BINANCE_TESTNET_API_KEY="your_key"
$env:BINANCE_TESTNET_API_SECRET="your_secret"
```

Or pass credentials directly using CLI flags.

## Usage

### MARKET order example

```powershell
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### LIMIT order example

```powershell
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 70000
```

### Passing credentials directly

```powershell
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --api-key YOUR_KEY --api-secret YOUR_SECRET
```

## Logs

Default runtime log file:

- `logs/trading_bot.log`

Included sample logs requested by task:

- `logs/market_order_example.log`
- `logs/limit_order_example.log`

## Assumptions

- Only USDT-M symbols are accepted by validation.
- `LIMIT` orders are placed with `timeInForce=GTC`.
- This bot is intentionally focused on order placement only (no position/risk management).
- Sample log files are included as examples of expected output format.
