"""Use case 002 of nasdaq100-weekly-drop: the moment is 2026-11-27 14:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/002/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-11-05 16:10", "kind": "split", "symbol": "NXPI", "phrase": "additional", "n": 3, "m": 1, "record": "2026-11-12", "payable": "2026-11-19", "trading": None},
    {"published": "2026-11-10 20:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-12-07"},
    {"published": "2026-11-13 21:00", "kind": "index", "index": "Nasdaq-100", "add": "DOCU", "remove": "KDP", "effective": "2026-12-21"},
    {"published": "2026-11-16 20:00", "kind": "index", "index": "Nasdaq-100", "add": "ALNY", "remove": "SBUX", "effective": "2026-11-23"},
    {"published": "2026-11-17 16:05", "kind": "dividend", "symbol": "CSCO", "amount": "0.41", "ex": "2026-11-24"},
    {"published": "2026-11-17 19:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-11-24"},
    {"published": "2026-11-18 20:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "SMCI", "remove": "ZM", "effective": "2026-11-23"},
    {"published": "2026-11-19 08:30", "kind": "other"},
    {"published": "2026-11-20 19:30", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-12-14"},
]
EXPECTED = weekly_drops("002", "2026-11-27 14:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
