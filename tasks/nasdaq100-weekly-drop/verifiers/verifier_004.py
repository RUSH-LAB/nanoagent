"""Use case 004 of nasdaq100-weekly-drop: the moment is 2026-01-20 08:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/004/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2025-12-19 17:00", "kind": "dividend", "symbol": "TTD", "amount": "0.84", "ex": "2026-01-06"},
    {"published": "2025-12-21 16:10", "kind": "dividend", "symbol": "FAST", "amount": "1.12", "ex": "2026-01-09"},
    {"published": "2025-12-23 16:30", "kind": "dividend", "symbol": "LULU", "amount": "1.52", "ex": "2026-01-12"},
    {"published": "2025-12-23 18:00", "kind": "dividend", "symbol": "AMD", "amount": "0.57", "ex": "2026-01-08"},
    {"published": "2025-12-24 20:00", "kind": "dividend", "symbol": "AMAT", "amount": "1.02", "ex": "2026-01-08"},
    {"published": "2025-12-24 20:10", "kind": "split", "symbol": "NXPI", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2025-12-31", "payable": "2026-01-06", "trading": None},
    {"published": "2025-12-25 16:00", "kind": "dividend", "symbol": "LIN", "amount": "1.27", "ex": "2026-01-09"},
    {"published": "2025-12-25 17:00", "kind": "split", "symbol": "MRVL", "phrase": "additional", "n": 1, "m": 2, "record": "2025-12-31", "payable": "2026-01-06", "trading": None},
    {"published": "2025-12-27 18:05", "kind": "split", "symbol": "GILD", "phrase": "for", "n": 3, "m": 1, "record": "2025-12-31", "payable": "2026-01-06", "trading": None},
    {"published": "2025-12-27 20:10", "kind": "dividend", "symbol": "MAR", "amount": "1.02", "ex": "2026-01-15"},
    {"published": "2025-12-28 19:10", "kind": "index", "index": "Nasdaq-100", "add": "XEL", "remove": "EXAS", "effective": "2026-01-02"},
    {"published": "2025-12-29 16:10", "kind": "rename", "symbol": "MNST", "new": "BRVN", "date": "2026-01-08"},
    {"published": "2025-12-30 16:00", "kind": "split", "symbol": "ADI", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-01-06", "payable": "2026-01-13", "trading": None},
    {"published": "2025-12-31 17:10", "kind": "split", "symbol": "AEP", "phrase": "for", "n": 4, "m": 1, "record": "2026-01-07", "payable": "2026-01-12", "trading": None},
    {"published": "2026-01-03 17:30", "kind": "dividend", "symbol": "GOOGL", "amount": "1.55", "ex": "2026-01-21"},
    {"published": "2026-01-03 19:10", "kind": "split", "symbol": "ASML", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-01-13"},
    {"published": "2026-01-04 20:05", "kind": "rename", "symbol": "QCOM", "new": "GLYD", "date": "2026-01-16"},
    {"published": "2026-01-05 17:10", "kind": "rename", "symbol": "AVGO", "new": "HXLN", "date": "2026-01-14"},
    {"published": "2026-01-05 18:10", "kind": "split", "symbol": "TEAM", "phrase": "for", "n": 3, "m": 2, "record": "2026-01-13", "payable": "2026-01-16", "trading": None},
    {"published": "2026-01-06 16:10", "kind": "split", "symbol": "TXN", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-01-13", "payable": "2026-01-16", "trading": "2026-01-20"},
    {"published": "2026-01-06 17:05", "kind": "index", "index": "Nasdaq Q-50", "add": "BMRN", "remove": "NBIX", "effective": "2026-01-15"},
    {"published": "2026-01-06 17:10", "kind": "other"},
    {"published": "2026-01-06 19:30", "kind": "other"},
    {"published": "2026-01-06 20:00", "kind": "dividend", "symbol": "REGN", "amount": "1.24", "ex": "2026-01-21"},
    {"published": "2026-01-07 17:05", "kind": "dividend", "symbol": "ABNB", "amount": "1.44", "ex": "2026-01-16"},
    {"published": "2026-01-07 17:10", "kind": "dividend", "symbol": "EA", "amount": "1.36", "ex": "2026-01-15"},
    {"published": "2026-01-07 18:05", "kind": "index", "index": "Nasdaq Biotechnology", "add": "LKQ", "remove": "POOL", "effective": "2026-01-13"},
    {"published": "2026-01-07 20:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "MDB", "effective": "2026-01-15"},
    {"published": "2026-01-08 16:00", "kind": "dividend", "symbol": "FTNT", "amount": "1.29", "ex": "2026-01-15"},
    {"published": "2026-01-08 20:00", "kind": "index", "index": "Nasdaq-100", "add": "ALNY", "remove": "BIIB", "effective": "2026-01-15"},
    {"published": "2026-01-08 20:05", "kind": "split", "symbol": "CSGP", "phrase": "for", "n": 2, "m": 1, "record": "2026-01-14", "payable": "2026-01-20", "trading": "2026-01-21"},
    {"published": "2026-01-09 16:00", "kind": "split", "symbol": "CSX", "phrase": "additional", "n": 2, "m": 1, "record": "2026-01-12", "payable": "2026-01-15", "trading": "2026-01-16"},
    {"published": "2026-01-09 16:10", "kind": "dividend", "symbol": "MCHP", "amount": "1.80", "ex": "2026-01-14"},
    {"published": "2026-01-09 19:30", "kind": "dividend", "symbol": "EXC", "amount": "0.30", "ex": "2026-01-21"},
    {"published": "2026-01-09 20:00", "kind": "other"},
    {"published": "2026-01-09 20:00", "kind": "other"},
    {"published": "2026-01-09 21:00", "kind": "index", "index": "Nasdaq-100", "add": "EBAY", "remove": "KHC", "effective": "2026-01-14"},
    {"published": "2026-01-10 16:30", "kind": "dividend", "symbol": "VRTX", "amount": "0.82", "ex": "2026-01-20"},
    {"published": "2026-01-10 18:30", "kind": "other"},
    {"published": "2026-01-11 18:05", "kind": "other"},
    {"published": "2026-01-11 20:10", "kind": "dividend", "symbol": "PDD", "amount": "0.63", "ex": "2026-01-22"},
    {"published": "2026-01-12 17:30", "kind": "dividend", "symbol": "ADSK", "amount": "0.42", "ex": "2026-01-22"},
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
