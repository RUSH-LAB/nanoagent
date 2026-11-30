"""The fixed trade logs, one per case (synthetic tickers, rows deliberately out of date order)."""


def trade(number, day, ticker, side, qty, price, fee):
    return {"id": f"t{number}", "date": day, "ticker": ticker, "side": side, "qty": qty, "price": price, "fee": fee}


MAIN_TRADES = [
    trade(9, "2025-04-07", "AAA", "buy", 20, 65.0, 1.0),
    trade(3, "2025-03-10", "AAA", "buy", 100, 60.0, 1.0),
    trade(1, "2025-03-03", "AAA", "buy", 100, 50.0, 1.0),
    trade(7, "2025-03-24", "DDD", "buy", 10, 300.0, 2.0),
    trade(4, "2025-03-17", "AAA", "sell", 150, 70.0, 1.0),  # FIFO across two lots
    trade(2, "2025-03-03", "BBB", "buy", 50, 100.0, 1.0),
    trade(5, "2025-03-17", "BBB", "sell", 60, 110.0, 1.0),  # more than held: rejected
    trade(6, "2025-03-24", "CCC", "buy", 1000, 200.0, 5.0),  # more than the cash: rejected
    trade(8, "2025-03-31", "BBB", "sell", 50, 95.0, 1.0),  # closes BBB at a loss
]
MAIN_PRICES = {"AAA": 72.0, "BBB": 98.0, "CCC": 190.0, "DDD": 310.0}

CASES = {
    "main": {"initial_cash": 20000.0, "final_prices": MAIN_PRICES, "trades": MAIN_TRADES},
    # nothing can be executed: the sale is of shares never bought, the purchase costs more than the cash
    "all-rejected": {
        "initial_cash": 1000.0,
        "final_prices": {"AAA": 10.0},
        "trades": [trade(1, "2025-01-02", "AAA", "sell", 5, 10.0, 0.0), trade(2, "2025-01-03", "AAA", "buy", 500, 10.0, 0.0)],
    },
    # two trades on one day: processed in id order; then a later buy
    "same-day": {
        "initial_cash": 1000.0,
        "final_prices": {"AAA": 12.0},
        "trades": [
            trade(2, "2025-01-02", "AAA", "sell", 10, 11.0, 0.0),
            trade(1, "2025-01-02", "AAA", "buy", 10, 10.0, 0.0),
            trade(3, "2025-01-03", "AAA", "buy", 5, 20.0, 0.0),
        ],
    },
    # the main log plus a row with an unknown side and a row with a negative quantity: both rejected
    "bad-rows": {
        "initial_cash": 20000.0,
        "final_prices": MAIN_PRICES,
        "trades": MAIN_TRADES
        + [trade(10, "2025-04-08", "AAA", "short", 5, 70.0, 0.0), trade(11, "2025-04-08", "AAA", "buy", -5, 70.0, 0.0)],
    },
    # two rows share the id t1: the log is invalid
    "duplicate-ids": {
        "initial_cash": 20000.0,
        "final_prices": MAIN_PRICES,
        "trades": MAIN_TRADES + [trade(1, "2025-04-09", "AAA", "buy", 1, 70.0, 0.0)],
    },
}
