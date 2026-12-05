"""Use case 001 of nasdaq100-weekly-drop: the moment is 2026-10-17 09:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/001/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-09-29 08:00", "kind": "other"},
    {"published": "2026-09-30 16:30", "kind": "split", "symbol": "LULU", "phrase": "additional", "n": 2, "m": 1, "record": "2026-10-02", "payable": "2026-10-09", "trading": None},
    {"published": "2026-10-01 16:05", "kind": "dividend", "symbol": "AAPL", "amount": "0.27", "ex": "2026-10-13"},
    {"published": "2026-10-01 17:00", "kind": "split", "symbol": "CDW", "phrase": "for", "n": 1, "m": 3, "record": None, "payable": None, "trading": "2026-10-09"},
    {"published": "2026-10-05 20:00", "kind": "index", "index": "Nasdaq-100", "add": "WDC", "remove": "CSGP", "effective": "2026-10-12"},
    {"published": "2026-10-05 20:05", "kind": "index", "index": "Nasdaq Q-50", "add": "INSM", "remove": "NTAP", "effective": "2026-10-12"},
    {"published": "2026-10-06 18:00", "kind": "index", "index": "Nasdaq-100", "add": "STX", "remove": "BIIB", "effective": "2026-10-19"},
    {"published": "2026-10-06 20:30", "kind": "index", "index": "Nasdaq-100", "add": "ALGN", "remove": "ROST", "effective": "2026-10-14"},
    {"published": "2026-10-07 16:15", "kind": "dividend", "symbol": "KDP", "amount": "3.00", "ex": "2026-10-14"},
    {"published": "2026-10-07 16:30", "kind": "split", "symbol": "TTD", "phrase": "for", "n": 2, "m": 1, "record": "2026-10-08", "payable": "2026-10-13", "trading": "2026-10-14"},
    {"published": "2026-10-08 08:00", "kind": "other"},
    {"published": "2026-10-09 18:00", "kind": "withdrawn", "add": "ALGN", "remove": "ROST"},
]
EXPECTED = weekly_drops("001", "2026-10-17 09:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
