"""Use case 004 of nasdaq100-weekly-drop: the moment is 2026-01-20 08:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/004/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2025-12-30 16:00", "kind": "split", "symbol": "ADI", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-01-06", "payable": "2026-01-13", "trading": None},
    {"published": "2026-01-07 20:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "MDB", "effective": "2026-01-15"},
    {"published": "2026-01-08 20:00", "kind": "index", "index": "Nasdaq-100", "add": "ALNY", "remove": "BIIB", "effective": "2026-01-15"},
    {"published": "2026-01-09 16:10", "kind": "dividend", "symbol": "MCHP", "amount": "1.80", "ex": "2026-01-14"},
    {"published": "2026-01-09 21:00", "kind": "index", "index": "Nasdaq-100", "add": "EBAY", "remove": "KHC", "effective": "2026-01-14"},
    {"published": "2026-01-12 20:00", "kind": "index", "index": "Nasdaq Q-50", "add": "SMCI", "remove": "ALGN", "effective": "2026-01-14"},
    {"published": "2026-01-12 20:30", "kind": "index", "index": "Nasdaq-100", "add": "ZM", "remove": "CHTR", "effective": "2026-01-22"},
    {"published": "2026-01-13 19:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "MDB", "effective": "2026-01-26"},
    {"published": "2026-01-13 20:00", "kind": "withdrawn", "add": "ALNY", "remove": "BIIB"},
    {"published": "2026-01-14 16:30", "kind": "split", "symbol": "ISRG", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-01-20"},
    {"published": "2026-01-15 08:00", "kind": "other"},
]
EXPECTED = weekly_drops("004", "2026-01-20 08:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
