import click
from bot.client import BinanceTestnetClient
from bot.orders import OrderManager
from bot.validators import OrderValidator, ValidationError

BANNER = """------------------------------------------------
* Binance Futures Testnet Trading Bot     *
* USDT-M Perpetuals Framework         *
------------------------------------------------"""

def print_section(title: str):
    click.echo("\n" + "="*48)
    click.echo(f"  {title}")
    click.echo("="*48)

def print_result(result):
    print_section("ORDER RESPONSE")
    click.echo(f"  Order ID     : {result.order_id}")
    click.echo(f"  Status       : {result.status}")
    click.echo(f"  Executed Qty : {result.executed_qty}")
    click.echo(f"  Avg Price    : {result.avg_price}")
    click.echo("="*48)
    if result.success:
        click.echo("\n  [SUCCESS] Order placed successfully!\n")
    else:
        click.echo(f"\n  [FAILURE] Order failed: {result.error_message}\n")

@click.group()
def cli():
    """Binance Futures Testnet Trading Bot CLI"""
    click.echo(BANNER)

@cli.command("place-order")
@click.option("--symbol",     required=True,  help="Trading pair e.g. BTCUSDT")
@click.option("--side",       required=True,
              type=click.Choice(["BUY", "SELL"], case_sensitive=False))
@click.option("--type",       "order_type", required=True,
              type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"],
                                case_sensitive=False))
@click.option("--qty",        required=True, type=float, help="Quantity to trade")
@click.option("--price",      default=None,  type=float,
              help="Limit price (required for LIMIT / STOP_LIMIT)")
@click.option("--stop-price", default=None,  type=float,
              help="Stop trigger price (required for STOP_LIMIT)")
def place_order(symbol, side, order_type, qty, price, stop_price):
    """Place a futures order on Binance Testnet."""
    print_section("ORDER REQUEST SUMMARY")
    click.echo(f"  Symbol     : {symbol.upper()}")
    click.echo(f"  Side       : {side.upper()}")
    click.echo(f"  Type       : {order_type.upper()}")
    click.echo(f"  Quantity   : {qty}")
    if price:      click.echo(f"  Price      : {price}")
    if stop_price: click.echo(f"  Stop Price : {stop_price}")
    click.echo("="*48)

    try:
        OrderValidator.validate_all(
            symbol=symbol, side=side, order_type=order_type,
            quantity=qty, price=price, stop_price=stop_price
        )
    except ValidationError as e:
        click.echo(f"\n  [ERROR] Validation failed:\n  {e}\n")
        return

    client = BinanceTestnetClient()
    mgr    = OrderManager(client)
    ot     = order_type.upper()

    if ot == "MARKET":
        result = mgr.place_market_order(symbol, side.upper(), qty)
    elif ot == "LIMIT":
        result = mgr.place_limit_order(symbol, side.upper(), qty, price)
    else:
        result = mgr.place_stop_limit_order(
            symbol, side.upper(), qty, price, stop_price
        )
    print_result(result)

@cli.command("open-orders")
@click.option("--symbol", default=None, help="Filter by symbol")
def open_orders(symbol):
    """List all open orders."""
    click.echo(BANNER)
    client = BinanceTestnetClient()
    try:
        orders = client.get_open_orders(symbol)
        if not orders:
            click.echo("  No open orders found.\n")
            return
        click.echo(f"\n  Found {len(orders)} open order(s):\n")
        for o in orders:
            click.echo(
                f"  [{o.get('orderId')}] {o.get('symbol')} "
                f"{o.get('side')} {o.get('type')} "
                f"qty={o.get('origQty')} price={o.get('price')} "
                f"status={o.get('status')}"
            )
    except Exception as e:
        click.echo(f"\n  [ERROR] Fetching open orders failed: {e}\n")

@cli.command("account")
def account():
    """Show futures account balance."""
    click.echo(BANNER)
    client = BinanceTestnetClient()
    try:
        info = client.get_account_info()
        click.echo(f"\n  Total Wallet Balance : {info.get('totalWalletBalance')} USDT")
        click.echo(f"  Available Balance    : {info.get('availableBalance')} USDT")
        click.echo(f"  Total Unrealized PnL : {info.get('totalUnrealizedProfit')} USDT\n")
    except Exception as e:
        click.echo(f"\n  [ERROR] Fetching account failed: {e}\n")

if __name__ == "__main__":
    cli()
