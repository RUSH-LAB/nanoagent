"""Use case 001 of nasdaq100-weekly-drop: the moment is 2026-10-17 09:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/001/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-09-17 17:00", "kind": "dividend", "symbol": "VRTX", "amount": "0.35", "ex": "2026-10-06"},
    {"published": "2026-09-22 16:10", "kind": "dividend", "symbol": "BKR", "amount": "1.53", "ex": "2026-10-09"},
    {"published": "2026-09-23 18:00", "kind": "dividend", "symbol": "CSX", "amount": "1.12", "ex": "2026-10-12"},
    {"published": "2026-09-24 16:10", "kind": "dividend", "symbol": "PANW", "amount": "1.48", "ex": "2026-10-09"},
    {"published": "2026-09-24 17:30", "kind": "dividend", "symbol": "AZN", "amount": "0.58", "ex": "2026-10-06"},
    {"published": "2026-09-24 18:30", "kind": "split", "symbol": "MAR", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2026-09-30", "payable": "2026-10-05", "trading": "2026-10-06"},
    {"published": "2026-09-24 19:00", "kind": "dividend", "symbol": "DXCM", "amount": "0.82", "ex": "2026-10-07"},
    {"published": "2026-09-25 18:05", "kind": "split", "symbol": "AMD", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-10-07"},
    {"published": "2026-09-25 20:05", "kind": "index", "index": "Nasdaq-100", "add": "DASH", "remove": "JKHY", "effective": "2026-10-01"},
    {"published": "2026-09-26 17:05", "kind": "dividend", "symbol": "MU", "amount": "1.35", "ex": "2026-10-13"},
    {"published": "2026-09-26 19:00", "kind": "dividend", "symbol": "AMGN", "amount": "0.20", "ex": "2026-10-13"},
    {"published": "2026-09-26 20:05", "kind": "split", "symbol": "TTWO", "phrase": "for", "n": 2, "m": 1, "record": "2026-10-06", "payable": "2026-10-09", "trading": "2026-10-12"},
    {"published": "2026-09-27 18:00", "kind": "rename", "symbol": "KLAC", "new": "LYRA", "date": "2026-10-08"},
    {"published": "2026-09-27 18:05", "kind": "split", "symbol": "DDOG", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-10-08"},
    {"published": "2026-09-27 20:05", "kind": "dividend", "symbol": "ZS", "amount": "0.49", "ex": "2026-10-06"},
    {"published": "2026-09-28 17:05", "kind": "dividend", "symbol": "GILD", "amount": "1.39", "ex": "2026-10-14"},
    {"published": "2026-09-28 18:10", "kind": "dividend", "symbol": "WBD", "amount": "1.46", "ex": "2026-10-13"},
    {"published": "2026-09-28 19:30", "kind": "dividend", "symbol": "XEL", "amount": "1.11", "ex": "2026-10-16"},
    {"published": "2026-09-29 08:00", "kind": "other"},
    {"published": "2026-09-30 16:30", "kind": "split", "symbol": "LULU", "phrase": "additional", "n": 2, "m": 1, "record": "2026-10-02", "payable": "2026-10-09", "trading": None},
    {"published": "2026-10-01 16:05", "kind": "dividend", "symbol": "AAPL", "amount": "0.27", "ex": "2026-10-13"},
    {"published": "2026-10-01 17:00", "kind": "split", "symbol": "CDW", "phrase": "for", "n": 1, "m": 3, "record": None, "payable": None, "trading": "2026-10-09"},
    {"published": "2026-10-01 19:00", "kind": "split", "symbol": "AVGO", "phrase": "for", "n": 3, "m": 1, "record": "2026-10-09", "payable": "2026-10-14", "trading": "2026-10-15"},
    {"published": "2026-10-02 16:10", "kind": "rename", "symbol": "NFLX", "new": "HXLN", "date": "2026-10-07"},
    {"published": "2026-10-02 19:00", "kind": "split", "symbol": "INTU", "phrase": "for", "n": 4, "m": 1, "record": "2026-10-06", "payable": "2026-10-09", "trading": "2026-10-12"},
    {"published": "2026-10-02 20:00", "kind": "rename", "symbol": "MSTR", "new": "ORBT", "date": "2026-10-08"},
    {"published": "2026-10-04 16:10", "kind": "other"},
    {"published": "2026-10-04 17:30", "kind": "other"},
    {"published": "2026-10-04 20:00", "kind": "other"},
    {"published": "2026-10-05 16:00", "kind": "other"},
    {"published": "2026-10-05 16:00", "kind": "other"},
    {"published": "2026-10-05 18:30", "kind": "split", "symbol": "EA", "phrase": "for", "n": 3, "m": 2, "record": "2026-10-09", "payable": "2026-10-14", "trading": None},
    {"published": "2026-10-05 20:00", "kind": "index", "index": "Nasdaq-100", "add": "WDC", "remove": "CSGP", "effective": "2026-10-12"},
    {"published": "2026-10-05 20:05", "kind": "index", "index": "Nasdaq Q-50", "add": "INSM", "remove": "NTAP", "effective": "2026-10-12"},
    {"published": "2026-10-06 16:00", "kind": "other"},
    {"published": "2026-10-06 18:00", "kind": "index", "index": "Nasdaq-100", "add": "STX", "remove": "BIIB", "effective": "2026-10-19"},
    {"published": "2026-10-06 18:10", "kind": "dividend", "symbol": "ABNB", "amount": "0.36", "ex": "2026-10-13"},
    {"published": "2026-10-06 18:30", "kind": "dividend", "symbol": "CTSH", "amount": "0.88", "ex": "2026-10-16"},
    {"published": "2026-10-06 20:30", "kind": "index", "index": "Nasdaq-100", "add": "ALGN", "remove": "ROST", "effective": "2026-10-14"},
    {"published": "2026-10-07 16:15", "kind": "dividend", "symbol": "KDP", "amount": "3.00", "ex": "2026-10-14"},
    {"published": "2026-10-07 16:30", "kind": "split", "symbol": "TTD", "phrase": "for", "n": 2, "m": 1, "record": "2026-10-08", "payable": "2026-10-13", "trading": "2026-10-14"},
    {"published": "2026-10-07 20:00", "kind": "index", "index": "Nasdaq Q-50", "add": "ULTA", "remove": "INCY", "effective": "2026-10-12"},
    {"published": "2026-10-08 08:00", "kind": "other"},
    {"published": "2026-10-08 18:00", "kind": "dividend", "symbol": "ON", "amount": "0.69", "ex": "2026-10-20"},
    {"published": "2026-10-08 18:05", "kind": "split", "symbol": "ARM", "phrase": "for", "n": 1, "m": 10, "record": None, "payable": None, "trading": "2026-10-19"},
    {"published": "2026-10-09 18:00", "kind": "withdrawn", "add": "ALGN", "remove": "ROST"},
    {"published": "2026-10-10 19:05", "kind": "split", "symbol": "CHTR", "phrase": "additional", "n": 2, "m": 1, "record": "2026-10-14", "payable": "2026-10-19", "trading": None},
    {"published": "2026-10-10 20:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "EXAS", "remove": "BMRN", "effective": "2026-10-16"},
    {"published": "2026-10-12 19:05", "kind": "dividend", "symbol": "INTC", "amount": "0.71", "ex": "2026-10-19"},
]
EXPECTED = weekly_drops("001", "2026-10-17 09:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
