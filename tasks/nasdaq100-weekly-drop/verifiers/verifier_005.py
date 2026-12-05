"""Use case 005 of nasdaq100-weekly-drop: the moment is 2026-07-06 07:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/005/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-06-04 19:05", "kind": "dividend", "symbol": "GILD", "amount": "0.97", "ex": "2026-06-23"},
    {"published": "2026-06-06 16:30", "kind": "dividend", "symbol": "CPRT", "amount": "1.16", "ex": "2026-06-23"},
    {"published": "2026-06-08 19:10", "kind": "dividend", "symbol": "CEG", "amount": "0.98", "ex": "2026-06-23"},
    {"published": "2026-06-10 16:05", "kind": "split", "symbol": "PAYX", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-06-25"},
    {"published": "2026-06-10 19:30", "kind": "dividend", "symbol": "META", "amount": "0.16", "ex": "2026-06-29"},
    {"published": "2026-06-11 16:30", "kind": "index", "index": "Nasdaq-100", "add": "VRSK", "remove": "INCY", "effective": "2026-06-17"},
    {"published": "2026-06-12 16:30", "kind": "split", "symbol": "TMUS", "phrase": "for", "n": 1, "m": 4, "record": None, "payable": None, "trading": "2026-06-26"},
    {"published": "2026-06-13 19:00", "kind": "dividend", "symbol": "LULU", "amount": "0.18", "ex": "2026-06-25"},
    {"published": "2026-06-14 18:00", "kind": "dividend", "symbol": "TXN", "amount": "0.97", "ex": "2026-06-23"},
    {"published": "2026-06-14 18:30", "kind": "dividend", "symbol": "VRTX", "amount": "1.16", "ex": "2026-06-25"},
    {"published": "2026-06-14 19:05", "kind": "dividend", "symbol": "FAST", "amount": "1.32", "ex": "2026-07-02"},
    {"published": "2026-06-15 20:30", "kind": "dividend", "symbol": "PLTR", "amount": "1.35", "ex": "2026-07-02"},
    {"published": "2026-06-16 16:10", "kind": "split", "symbol": "MDB", "phrase": "for", "n": 1, "m": 10, "record": None, "payable": None, "trading": "2026-06-29"},
    {"published": "2026-06-16 16:10", "kind": "split", "symbol": "MELI", "phrase": "for", "n": 4, "m": 1, "record": "2026-06-22", "payable": "2026-06-25", "trading": None},
    {"published": "2026-06-16 16:30", "kind": "split", "symbol": "DDOG", "phrase": "additional", "n": 1, "m": 2, "record": "2026-06-19", "payable": "2026-06-26", "trading": None},
    {"published": "2026-06-16 18:10", "kind": "dividend", "symbol": "AXON", "amount": "1.01", "ex": "2026-06-29"},
    {"published": "2026-06-17 17:05", "kind": "rename", "symbol": "CDW", "new": "BRVN", "date": "2026-06-29"},
    {"published": "2026-06-17 19:00", "kind": "split", "symbol": "TTD", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-06-24"},
    {"published": "2026-06-17 19:00", "kind": "dividend", "symbol": "TSLA", "amount": "0.46", "ex": "2026-07-07"},
    {"published": "2026-06-17 19:05", "kind": "dividend", "symbol": "BKNG", "amount": "0.63", "ex": "2026-06-30"},
    {"published": "2026-06-18 16:30", "kind": "split", "symbol": "WBD", "phrase": "additional", "n": 1, "m": 2, "record": "2026-06-24", "payable": "2026-06-29", "trading": "2026-06-30"},
    {"published": "2026-06-18 17:30", "kind": "dividend", "symbol": "NXPI", "amount": "0.56", "ex": "2026-06-30"},
    {"published": "2026-06-19 17:05", "kind": "split", "symbol": "ODFL", "phrase": "for", "n": 3, "m": 1, "record": "2026-06-26", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-19 18:05", "kind": "dividend", "symbol": "CRWD", "amount": "0.45", "ex": "2026-07-06"},
    {"published": "2026-06-20 17:00", "kind": "other"},
    {"published": "2026-06-20 18:00", "kind": "split", "symbol": "ZS", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-06-25", "payable": "2026-06-30", "trading": "2026-07-01"},
    {"published": "2026-06-20 19:30", "kind": "other"},
    {"published": "2026-06-21 17:00", "kind": "split", "symbol": "GFS", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2026-06-26", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-22 19:30", "kind": "rename", "symbol": "ADSK", "new": "RVNT", "date": "2026-07-01"},
    {"published": "2026-06-22 20:00", "kind": "index", "index": "Nasdaq-100", "add": "TER", "remove": "LIN", "effective": "2026-06-29"},
    {"published": "2026-06-22 20:00", "kind": "dividend", "symbol": "MNST", "amount": "0.94", "ex": "2026-07-02"},
    {"published": "2026-06-22 20:05", "kind": "dividend", "symbol": "IDXX", "amount": "0.32", "ex": "2026-07-07"},
    {"published": "2026-06-22 20:10", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "INSM", "remove": "ZM", "effective": "2026-06-29"},
    {"published": "2026-06-23 16:30", "kind": "rename", "symbol": "SHOP", "new": "SHPF", "date": "2026-06-29"},
    {"published": "2026-06-23 17:05", "kind": "other"},
    {"published": "2026-06-23 19:00", "kind": "other"},
    {"published": "2026-06-23 19:05", "kind": "other"},
    {"published": "2026-06-24 16:00", "kind": "other"},
    {"published": "2026-06-24 16:10", "kind": "rename", "symbol": "GOOG", "new": "KOVA", "date": "2026-07-01"},
    {"published": "2026-06-24 16:30", "kind": "split", "symbol": "MAR", "phrase": "for", "n": 3, "m": 1, "record": "2026-06-25", "payable": "2026-06-29", "trading": "2026-06-30"},
    {"published": "2026-06-24 20:05", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "EXAS", "remove": "TSCO", "effective": "2026-06-30"},
    {"published": "2026-06-25 16:05", "kind": "dividend", "symbol": "PEP", "amount": "1.42", "ex": "2026-07-01"},
    {"published": "2026-06-25 16:05", "kind": "index", "index": "Nasdaq Biotechnology", "add": "ULTA", "remove": "LKQ", "effective": "2026-07-02"},
    {"published": "2026-06-25 18:05", "kind": "split", "symbol": "AEP", "phrase": "additional", "n": 1, "m": 1, "record": "2026-06-29", "payable": "2026-07-02", "trading": None},
    {"published": "2026-06-29 16:30", "kind": "split", "symbol": "SHPF", "phrase": "additional", "n": 2, "m": 1, "record": "2026-06-30", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-30 08:00", "kind": "other"},
    {"published": "2026-07-01 17:00", "kind": "rename", "symbol": "KOVA", "new": "QUIL", "date": "2026-07-02"},
]
EXPECTED = weekly_drops("005", "2026-07-06 07:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
