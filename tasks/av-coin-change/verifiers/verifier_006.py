"""Use case 006 of av-coin-change: 1002 decking screws from the 4.5 x 50 mm packs on the supplier's price list."""

import re
from pathlib import Path

from coins import answer, check_answer

PRICE_LIST = Path(__file__).resolve().parent.parent / "use-cases/files/006/Harbour_Fixings_trade_prices_Dec.txt"
# The pack sizes of the 4.5 x 50 mm screws, read from the price list's lines for that screw.
SIZES = sorted(int(size) for size in re.findall(r"^4\.5 x 50 mm\s+\w+ of (\d+)", PRICE_LIST.read_text(encoding="utf-8"), re.M))
AMOUNT = 1002
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
