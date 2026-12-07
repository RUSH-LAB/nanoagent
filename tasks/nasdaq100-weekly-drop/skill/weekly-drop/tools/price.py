"""The price engine over a tick file (trades.csv: time,symbol,type,price,orig_time,orig_price; New York time).

    python price.py SYMBOL "YYYY-MM-DD HH:MM[:SS]"            the last trade of SYMBOL at or before that moment
    python price.py SYMBOL "YYYY-MM-DD HH:MM[:SS]" "YYYY-MM-DD HH:MM[:SS]"   every trade of SYMBOL from the first moment to the second

It reads trades.csv in the current folder, or the file named by the environment variable TRADES.
Each trade prints as `SYMBOL YYYY-MM-DD HH:MM:SS PRICE`, whatever session it was in, as first reported: it skips the
cancel and correction rows and does not apply them.
"""

import csv
import os
import sys
from datetime import datetime


def moment(text):
    try:
        return datetime.strptime(text if text.count(":") == 2 else text + ":00", "%Y-%m-%d %H:%M:%S")
    except ValueError:
        sys.exit(f"{text!r} is not a time: give each as one argument, YYYY-MM-DD HH:MM[:SS]")


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    symbol, times = sys.argv[1], [moment(arg) for arg in sys.argv[2:]]
    with open(os.environ.get("TRADES", "trades.csv"), encoding="utf-8", newline="") as file:
        trades = [row for row in csv.DictReader(file) if row["symbol"] == symbol and row["type"] == "trade"]
    trades.sort(key=lambda row: row["time"])
    if len(times) == 1:
        trades = [row for row in trades if moment(row["time"]) <= times[0]][-1:]
    else:
        trades = [row for row in trades if times[0] <= moment(row["time"]) <= times[1]]
    if not trades:
        sys.exit(f"{symbol}: no trade in that time")
    for row in trades:
        print(row["symbol"], row["time"], row["price"])


if __name__ == "__main__":
    main()
