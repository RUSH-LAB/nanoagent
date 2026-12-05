"""Use case 003 of nasdaq100-weekly-drop: the moment is 2026-12-03 10:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/003/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-11-23 16:30", "kind": "rename", "symbol": "PYPL", "new": "PAYP", "date": "2026-11-30"},
    {"published": "2026-11-23 20:00", "kind": "index", "index": "Nasdaq-100", "add": "MPWR", "remove": "WBD", "effective": "2026-11-30"},
    {"published": "2026-11-24 16:45", "kind": "split", "symbol": "ZS", "phrase": "for", "n": 1, "m": 8, "record": None, "payable": None, "trading": "2026-11-30"},
    {"published": "2026-11-24 17:15", "kind": "split", "symbol": "PYPL", "phrase": "for", "n": 1, "m": 3, "record": None, "payable": None, "trading": "2026-12-01"},
    {"published": "2026-11-24 20:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-07"},
    {"published": "2026-11-25 16:05", "kind": "dividend", "symbol": "COST", "amount": "1.30", "ex": "2026-12-04"},
    {"published": "2026-11-27 18:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-01"},
    {"published": "2026-11-30 08:00", "kind": "other"},
]
EXPECTED = weekly_drops("003", "2026-12-03 10:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
