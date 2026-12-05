"""Use case 002 of nasdaq100-weekly-drop: the moment is 2026-11-27 14:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/002/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-10-24 19:10", "kind": "dividend", "symbol": "CDW", "amount": "0.23", "ex": "2026-11-13"},
    {"published": "2026-10-24 19:10", "kind": "dividend", "symbol": "DDOG", "amount": "0.27", "ex": "2026-11-13"},
    {"published": "2026-10-26 20:00", "kind": "dividend", "symbol": "BKNG", "amount": "1.42", "ex": "2026-11-13"},
    {"published": "2026-10-27 20:30", "kind": "dividend", "symbol": "ABNB", "amount": "1.04", "ex": "2026-11-16"},
    {"published": "2026-11-01 20:05", "kind": "split", "symbol": "BKR", "phrase": "for", "n": 3, "m": 2, "record": "2026-11-11", "payable": "2026-11-16", "trading": "2026-11-17"},
    {"published": "2026-11-03 20:00", "kind": "split", "symbol": "WBD", "phrase": "for", "n": 2, "m": 1, "record": "2026-11-11", "payable": "2026-11-16", "trading": "2026-11-17"},
    {"published": "2026-11-05 16:10", "kind": "split", "symbol": "NXPI", "phrase": "additional", "n": 3, "m": 1, "record": "2026-11-12", "payable": "2026-11-19", "trading": None},
    {"published": "2026-11-06 16:30", "kind": "split", "symbol": "FAST", "phrase": "additional", "n": 1, "m": 1, "record": "2026-11-12", "payable": "2026-11-17", "trading": "2026-11-18"},
    {"published": "2026-11-06 17:00", "kind": "index", "index": "Nasdaq-100", "add": "TTD", "remove": "EXAS", "effective": "2026-11-11"},
    {"published": "2026-11-07 17:00", "kind": "split", "symbol": "NVDA", "phrase": "for", "n": 3, "m": 1, "record": "2026-11-17", "payable": "2026-11-20", "trading": "2026-11-23"},
    {"published": "2026-11-07 18:00", "kind": "split", "symbol": "KLAC", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-11-18"},
    {"published": "2026-11-08 17:05", "kind": "dividend", "symbol": "PLTR", "amount": "0.12", "ex": "2026-11-16"},
    {"published": "2026-11-09 16:10", "kind": "dividend", "symbol": "PCAR", "amount": "0.27", "ex": "2026-11-23"},
    {"published": "2026-11-10 17:30", "kind": "split", "symbol": "EA", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-11-20", "payable": "2026-11-25", "trading": "2026-11-27"},
    {"published": "2026-11-10 18:30", "kind": "split", "symbol": "SHOP", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-11-25"},
    {"published": "2026-11-10 20:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-12-07"},
    {"published": "2026-11-11 19:10", "kind": "split", "symbol": "AVGO", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2026-11-18", "payable": "2026-11-23", "trading": None},
    {"published": "2026-11-11 20:30", "kind": "dividend", "symbol": "AMGN", "amount": "1.27", "ex": "2026-12-01"},
    {"published": "2026-11-12 16:10", "kind": "dividend", "symbol": "TXN", "amount": "0.27", "ex": "2026-11-25"},
    {"published": "2026-11-12 18:10", "kind": "rename", "symbol": "KHC", "new": "RVNT", "date": "2026-11-20"},
    {"published": "2026-11-13 18:10", "kind": "dividend", "symbol": "CRWD", "amount": "0.61", "ex": "2026-12-02"},
    {"published": "2026-11-13 19:00", "kind": "other"},
    {"published": "2026-11-13 20:05", "kind": "other"},
    {"published": "2026-11-13 21:00", "kind": "index", "index": "Nasdaq-100", "add": "DOCU", "remove": "KDP", "effective": "2026-12-21"},
    {"published": "2026-11-14 16:00", "kind": "dividend", "symbol": "AAPL", "amount": "0.48", "ex": "2026-11-25"},
    {"published": "2026-11-14 16:10", "kind": "split", "symbol": "MDLZ", "phrase": "for", "n": 1, "m": 10, "record": None, "payable": None, "trading": "2026-11-27"},
    {"published": "2026-11-14 17:00", "kind": "dividend", "symbol": "HON", "amount": "0.16", "ex": "2026-11-24"},
    {"published": "2026-11-15 19:00", "kind": "other"},
    {"published": "2026-11-16 16:10", "kind": "dividend", "symbol": "AMD", "amount": "0.49", "ex": "2026-12-02"},
    {"published": "2026-11-16 16:30", "kind": "dividend", "symbol": "ADI", "amount": "1.30", "ex": "2026-11-24"},
    {"published": "2026-11-16 17:10", "kind": "other"},
    {"published": "2026-11-16 18:30", "kind": "other"},
    {"published": "2026-11-16 19:30", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "BMRN", "remove": "NBIX", "effective": "2026-11-25"},
    {"published": "2026-11-16 20:00", "kind": "index", "index": "Nasdaq-100", "add": "ALNY", "remove": "SBUX", "effective": "2026-11-23"},
    {"published": "2026-11-17 16:05", "kind": "dividend", "symbol": "CSCO", "amount": "0.41", "ex": "2026-11-24"},
    {"published": "2026-11-17 16:10", "kind": "other"},
    {"published": "2026-11-17 17:10", "kind": "dividend", "symbol": "ZS", "amount": "0.11", "ex": "2026-12-02"},
    {"published": "2026-11-17 19:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-11-24"},
    {"published": "2026-11-17 19:30", "kind": "index", "index": "Nasdaq Q-50", "add": "UTHR", "remove": "LKQ", "effective": "2026-11-24"},
    {"published": "2026-11-18 20:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "SMCI", "remove": "ZM", "effective": "2026-11-23"},
    {"published": "2026-11-19 08:30", "kind": "other"},
    {"published": "2026-11-19 20:05", "kind": "rename", "symbol": "MSFT", "new": "IVRA", "date": "2026-11-25"},
    {"published": "2026-11-20 18:00", "kind": "dividend", "symbol": "CSGP", "amount": "0.88", "ex": "2026-11-30"},
    {"published": "2026-11-20 18:05", "kind": "dividend", "symbol": "AMAT", "amount": "0.86", "ex": "2026-11-27"},
    {"published": "2026-11-20 19:30", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-12-14"},
    {"published": "2026-11-21 20:10", "kind": "rename", "symbol": "GOOG", "new": "BRVN", "date": "2026-11-25"},
]
EXPECTED = weekly_drops("002", "2026-11-27 14:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
