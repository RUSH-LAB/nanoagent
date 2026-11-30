"""The fixed stock universe (synthetic tickers and scores) and one set of limits per case."""

UNIVERSE = [
    ("AAA", "Tech", 0.92), ("BBB", "Tech", 0.81), ("CCC", "Tech", 0.77),
    ("DDD", "Health", 0.66), ("EEE", "Health", 0.40), ("FFF", "Energy", 0.35),
    ("GGG", "Energy", 0.10), ("HHH", "Finance", -0.20), ("III", "Finance", 0.55),
    ("JJJ", "Utilities", 0.05),
]
NEGATIVE = [(t, s, -abs(c) - 0.05) for t, s, c in UNIVERSE]


def case(limits, universe=UNIVERSE):
    """limits: (max_position, max_sector, min_cash)."""
    return {
        "max_position": limits[0],
        "max_sector": limits[1],
        "min_cash": limits[2],
        "universe": [{"ticker": t, "sector": s, "score": c} for t, s, c in universe],
    }


CASES = {
    "conservative": case((0.10, 0.30, 0.20)),
    "moderate": case((0.20, 0.40, 0.10)),
    "aggressive": case((0.35, 0.60, 0.00)),
    # every score is below 0: the best allocation is all cash
    "all-negative": case((0.20, 0.40, 0.10), NEGATIVE),
    # a cash floor above 100% cannot be met: invalid input
    "bad-limits": case((0.20, 0.40, 1.20)),
}
