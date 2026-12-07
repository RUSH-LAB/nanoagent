"""Use case 005 of nasdaq100-weekly-drop: the moment is 2026-07-06 07:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/005/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-06-05 18:00", "kind": "dividend", "symbol": "TSLA", "amount": "1.21", "ex": "2026-06-22"},
    {"published": "2026-06-06 20:05", "kind": "dividend", "symbol": "AXON", "amount": "1.49", "ex": "2026-06-22"},
    {"published": "2026-06-10 16:05", "kind": "split", "symbol": "PCAR", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-06-25"},
    {"published": "2026-06-10 17:30", "kind": "dividend", "symbol": "MRVL", "amount": "0.66", "ex": "2026-06-26"},
    {"published": "2026-06-12 16:30", "kind": "split", "symbol": "TMUS", "phrase": "for", "n": 1, "m": 4, "record": None, "payable": None, "trading": "2026-06-26"},
    {"published": "2026-06-12 19:00", "kind": "index", "index": "Nasdaq-100", "add": "TTD", "remove": "INCY", "effective": "2026-06-17", "when": "open"},
    {"published": "2026-06-13 20:05", "kind": "dividend", "symbol": "CDW", "amount": "0.59", "ex": "2026-06-24"},
    {"published": "2026-06-14 17:00", "kind": "dividend", "symbol": "DXCM", "amount": "1.35", "ex": "2026-07-01"},
    {"published": "2026-06-14 18:00", "kind": "dividend", "symbol": "CTAS", "amount": "0.97", "ex": "2026-07-02"},
    {"published": "2026-06-15 18:05", "kind": "dividend", "symbol": "TXN", "amount": "1.43", "ex": "2026-07-01"},
    {"published": "2026-06-15 18:05", "kind": "dividend", "symbol": "LRCX", "amount": "0.17", "ex": "2026-06-30"},
    {"published": "2026-06-15 20:05", "kind": "dividend", "symbol": "CEG", "amount": "0.52", "ex": "2026-07-01"},
    {"published": "2026-06-16 16:10", "kind": "split", "symbol": "MDB", "phrase": "for", "n": 1, "m": 10, "record": None, "payable": None, "trading": "2026-06-29"},
    {"published": "2026-06-16 16:10", "kind": "split", "symbol": "META", "phrase": "for", "n": 4, "m": 1, "record": "2026-06-22", "payable": "2026-06-25", "trading": None},
    {"published": "2026-06-16 16:30", "kind": "split", "symbol": "DDOG", "phrase": "additional", "n": 1, "m": 2, "record": "2026-06-19", "payable": "2026-06-26", "trading": None},
    {"published": "2026-06-16 20:05", "kind": "dividend", "symbol": "FTNT", "amount": "0.68", "ex": "2026-07-02"},
    {"published": "2026-06-17 17:05", "kind": "rename", "symbol": "GOOG", "new": "BRVN", "date": "2026-06-29"},
    {"published": "2026-06-17 18:30", "kind": "dividend", "symbol": "ODFL", "amount": "0.77", "ex": "2026-06-30"},
    {"published": "2026-06-17 19:00", "kind": "split", "symbol": "TTWO", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-06-24"},
    {"published": "2026-06-18 16:05", "kind": "dividend", "symbol": "PLTR", "amount": "1.49", "ex": "2026-07-02"},
    {"published": "2026-06-18 16:30", "kind": "split", "symbol": "WBD", "phrase": "additional", "n": 1, "m": 2, "record": "2026-06-24", "payable": "2026-06-29", "trading": "2026-06-30"},
    {"published": "2026-06-18 17:00", "kind": "spinoff", "symbol": "MDLZ", "ex": "2026-06-26", "factor": "0.8500"},
    {"published": "2026-06-18 17:10", "kind": "dividend", "symbol": "AZN", "amount": "0.33", "ex": "2026-06-25"},
    {"published": "2026-06-18 17:10", "kind": "dividend", "symbol": "GOOGL", "amount": "1.57", "ex": "2026-06-26"},
    {"published": "2026-06-19 16:10", "kind": "dividend", "symbol": "ADI", "amount": "0.90", "ex": "2026-06-30"},
    {"published": "2026-06-19 17:05", "kind": "split", "symbol": "ON", "phrase": "for", "n": 3, "m": 1, "record": "2026-06-26", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-20 18:00", "kind": "split", "symbol": "ZS", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-06-25", "payable": "2026-06-30", "trading": "2026-07-01"},
    {"published": "2026-06-20 19:05", "kind": "other"},
    {"published": "2026-06-21 16:00", "kind": "other"},
    {"published": "2026-06-21 17:00", "kind": "split", "symbol": "GFS", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2026-06-26", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-21 20:05", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "EXAS", "remove": "TSCO", "effective": "2026-06-30", "when": "open"},
    {"published": "2026-06-22 17:10", "kind": "other"},
    {"published": "2026-06-22 19:05", "kind": "other"},
    {"published": "2026-06-22 19:30", "kind": "rename", "symbol": "ADSK", "new": "RVNT", "date": "2026-07-01"},
    {"published": "2026-06-22 20:00", "kind": "index", "index": "Nasdaq-100", "add": "TER", "remove": "LIN", "effective": "2026-06-30", "when": "open"},
    {"published": "2026-06-22 20:10", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "INSM", "remove": "ZM", "effective": "2026-06-29", "when": "open"},
    {"published": "2026-06-23 16:30", "kind": "rename", "symbol": "SHOP", "new": "SHPF", "date": "2026-06-29"},
    {"published": "2026-06-24 16:10", "kind": "rename", "symbol": "NXPI", "new": "KOVA", "date": "2026-07-01"},
    {"published": "2026-06-24 16:30", "kind": "split", "symbol": "MAR", "phrase": "for", "n": 3, "m": 1, "record": "2026-06-25", "payable": "2026-06-29", "trading": "2026-06-30"},
    {"published": "2026-06-24 17:05", "kind": "other"},
    {"published": "2026-06-25 16:05", "kind": "dividend", "symbol": "PEP", "amount": "1.42", "ex": "2026-07-01"},
    {"published": "2026-06-25 16:05", "kind": "index", "index": "Nasdaq Biotechnology", "add": "ULTA", "remove": "LKQ", "effective": "2026-07-02", "when": "open"},
    {"published": "2026-06-25 18:05", "kind": "split", "symbol": "AEP", "phrase": "additional", "n": 1, "m": 1, "record": "2026-06-29", "payable": "2026-07-02", "trading": None},
    {"published": "2026-06-25 18:10", "kind": "other"},
    {"published": "2026-06-26 18:05", "kind": "dividend", "symbol": "APP", "amount": "1.13", "ex": "2026-07-06"},
    {"published": "2026-06-29 16:30", "kind": "split", "symbol": "SHPF", "phrase": "additional", "n": 2, "m": 1, "record": "2026-06-30", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-30 08:00", "kind": "other"},
    {"published": "2026-07-01 17:00", "kind": "rename", "symbol": "KOVA", "new": "QUIL", "date": "2026-07-02"},
]
EXPECTED = weekly_drops("005", "2026-07-06 07:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
