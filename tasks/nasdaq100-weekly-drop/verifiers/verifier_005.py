"""Use case 005 of nasdaq100-weekly-drop: the moment is 2026-07-06 07:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/005/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-06-12 16:30", "kind": "split", "symbol": "TMUS", "phrase": "for", "n": 1, "m": 4, "record": None, "payable": None, "trading": "2026-06-26"},
    {"published": "2026-06-16 16:30", "kind": "split", "symbol": "DDOG", "phrase": "additional", "n": 1, "m": 2, "record": "2026-06-19", "payable": "2026-06-26", "trading": None},
    {"published": "2026-06-22 20:00", "kind": "index", "index": "Nasdaq-100", "add": "TER", "remove": "LIN", "effective": "2026-06-29"},
    {"published": "2026-06-22 20:10", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "INSM", "remove": "ZM", "effective": "2026-06-29"},
    {"published": "2026-06-23 16:30", "kind": "rename", "symbol": "SHOP", "new": "SHPF", "date": "2026-06-29"},
    {"published": "2026-06-24 16:30", "kind": "split", "symbol": "MAR", "phrase": "for", "n": 3, "m": 1, "record": "2026-06-25", "payable": "2026-06-29", "trading": "2026-06-30"},
    {"published": "2026-06-25 16:05", "kind": "dividend", "symbol": "PEP", "amount": "1.42", "ex": "2026-07-01"},
    {"published": "2026-06-29 16:30", "kind": "split", "symbol": "SHPF", "phrase": "additional", "n": 2, "m": 1, "record": "2026-06-30", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-30 08:00", "kind": "other"},
]
EXPECTED = weekly_drops("005", "2026-07-06 07:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
