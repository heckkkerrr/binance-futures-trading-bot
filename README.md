# Binance Futures Testnet Trading Bot

A lightweight Python CLI application to place and manage orders on the 
Binance USDT-M Futures Testnet. Built with clean separation of concerns — 
API client, order logic, and CLI are fully decoupled.

## Project Structure

trading_bot/
├── bot/
│   ├── __init__.py          # Package exports
│   ├── client.py            # Binance API client (auth, requests, signing)
│   ├── orders.py            # Order placement logic (MARKET, LIMIT, STOP_LIMIT)
│   ├── validators.py        # Input validation with clear error messages
│   └── logging_config.py   # Rotating file + console logger setup
├── logs/                    # Auto-created. Stores trading_bot.log
├── cli.py                   # CLI entry point (Click-based)
├── .env.example             # Template for API credentials
├── README.md
└── requirements.txt

## Prerequisites
- Python 3.10+
- A free Binance Futures Testnet account

## Setup

### 1. Clone and install
    git clone <your-repo-url>
    cd trading_bot
    pip install -r requirements.txt

### 2. Create a Testnet account
1. Go to https://testnet.binancefuture.com
2. Sign up / log in
3. Go to API Management → Generate API Key
4. Copy your API Key and Secret

### 3. Configure credentials
    cp .env.example .env
    # Edit .env and paste your API key and secret

## Usage

### Place a Market Order
    python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

Expected output:
    ╔══════════════════════════════════════════════╗
    ║         Binance Futures Testnet Bot          ║
    ╚══════════════════════════════════════════════╝

    ================================================
       ORDER REQUEST SUMMARY
    ================================================
      Symbol     : BTCUSDT
      Side       : BUY
      Type       : MARKET
      Quantity   : 0.001
    ================================================
    ================================================
       ORDER RESPONSE
    ================================================
      Order ID     : 3280547892
      Status       : FILLED
      Executed Qty : 0.001
      Avg Price    : 43250.1
    ================================================

        Order placed successfully!

### Place a Limit Order
    python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 50000

### Place a Stop-Limit Order (Bonus)
    python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_LIMIT --qty 0.001 --price 49000 --stop-price 49500

### Check Open Orders
    python cli.py open-orders --symbol BTCUSDT

### Check Account Balance
    python cli.py account

## Error Handling

| Error Type         | What the bot does                              |
|--------------------|------------------------------------------------|
| Invalid symbol     | Prints validation error, exits cleanly         |
| Missing price      | Tells user price is required for LIMIT orders  |
| API error          | Prints Binance error code and message          |
| Network timeout    | Logs error, prints friendly failure message    |
| Missing .env creds | Warning logged, API call will return 401       |

## Logging

All activity is logged to logs/trading_bot.log automatically.
- Rotating: max 5MB per file, keeps 3 backups
- Format: TIMESTAMP | LEVEL | MODULE | message
- Console shows INFO and above; log file captures DEBUG and above
- Sample logs available in logs/market_order_sample.log and logs/limit_order_sample.log

## Assumptions
- All orders use USDT-M Perpetual Futures on the Testnet
- STOP_LIMIT maps to Binance order type "STOP" (stop-limit for futures)
- Credentials are never hardcoded — always loaded from .env
- Quantity precision is not auto-adjusted (use values valid for the symbol)
