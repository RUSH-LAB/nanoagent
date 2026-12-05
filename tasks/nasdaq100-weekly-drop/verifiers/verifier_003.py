"""Use case 003 of nasdaq100-weekly-drop: the moment is 2026-12-03 10:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/003/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-11-03 17:00", "kind": "dividend", "symbol": "KLAC", "amount": "0.62", "ex": "2026-11-23"},
    {"published": "2026-11-04 16:10", "kind": "dividend", "symbol": "NVDA", "amount": "0.96", "ex": "2026-11-23"},
    {"published": "2026-11-07 18:05", "kind": "dividend", "symbol": "TTD", "amount": "0.68", "ex": "2026-11-20"},
    {"published": "2026-11-07 19:10", "kind": "dividend", "symbol": "SBUX", "amount": "1.24", "ex": "2026-11-24"},
    {"published": "2026-11-09 20:30", "kind": "split", "symbol": "SHOP", "phrase": "for", "n": 3, "m": 1, "record": "2026-11-16", "payable": "2026-11-19", "trading": None},
    {"published": "2026-11-10 18:05", "kind": "index", "index": "Nasdaq-100", "add": "CRWD", "remove": "EXAS", "effective": "2026-11-17"},
    {"published": "2026-11-12 16:05", "kind": "rename", "symbol": "ASML", "new": "MAVN", "date": "2026-11-24"},
    {"published": "2026-11-12 18:30", "kind": "rename", "symbol": "CTSH", "new": "EONS", "date": "2026-11-24"},
    {"published": "2026-11-13 16:10", "kind": "dividend", "symbol": "DASH", "amount": "1.17", "ex": "2026-11-30"},
    {"published": "2026-11-13 17:10", "kind": "dividend", "symbol": "CHTR", "amount": "1.18", "ex": "2026-11-25"},
    {"published": "2026-11-13 18:00", "kind": "split", "symbol": "TXN", "phrase": "additional", "n": 1, "m": 2, "record": "2026-11-17", "payable": "2026-11-20", "trading": None},
    {"published": "2026-11-14 16:10", "kind": "dividend", "symbol": "MRVL", "amount": "1.02", "ex": "2026-12-02"},
    {"published": "2026-11-16 17:05", "kind": "dividend", "symbol": "KDP", "amount": "0.17", "ex": "2026-11-25"},
    {"published": "2026-11-16 17:05", "kind": "dividend", "symbol": "TSLA", "amount": "0.24", "ex": "2026-11-24"},
    {"published": "2026-11-17 17:10", "kind": "dividend", "symbol": "MDB", "amount": "0.42", "ex": "2026-11-24"},
    {"published": "2026-11-17 20:05", "kind": "dividend", "symbol": "EXC", "amount": "1.49", "ex": "2026-12-07"},
    {"published": "2026-11-18 16:30", "kind": "split", "symbol": "TTWO", "phrase": "for", "n": 1, "m": 5, "record": None, "payable": None, "trading": "2026-11-27"},
    {"published": "2026-11-18 20:30", "kind": "dividend", "symbol": "ADI", "amount": "1.13", "ex": "2026-12-07"},
    {"published": "2026-11-19 16:05", "kind": "other"},
    {"published": "2026-11-19 17:00", "kind": "dividend", "symbol": "LULU", "amount": "0.33", "ex": "2026-12-04"},
    {"published": "2026-11-19 17:05", "kind": "split", "symbol": "AMZN", "phrase": "for", "n": 2, "m": 1, "record": "2026-11-24", "payable": "2026-11-30", "trading": "2026-12-01"},
    {"published": "2026-11-19 19:30", "kind": "dividend", "symbol": "CSCO", "amount": "0.92", "ex": "2026-12-03"},
    {"published": "2026-11-19 20:30", "kind": "split", "symbol": "NXPI", "phrase": "for", "n": 1, "m": 10, "record": None, "payable": None, "trading": "2026-11-25"},
    {"published": "2026-11-20 16:10", "kind": "other"},
    {"published": "2026-11-20 18:10", "kind": "dividend", "symbol": "MU", "amount": "0.85", "ex": "2026-12-02"},
    {"published": "2026-11-20 20:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "POOL", "remove": "UTHR", "effective": "2026-11-27"},
    {"published": "2026-11-22 17:00", "kind": "split", "symbol": "FANG", "phrase": "additional", "n": 1, "m": 1, "record": "2026-11-25", "payable": "2026-12-01", "trading": None},
    {"published": "2026-11-22 17:00", "kind": "split", "symbol": "PDD", "phrase": "additional", "n": 2, "m": 1, "record": "2026-11-27", "payable": "2026-12-02", "trading": None},
    {"published": "2026-11-22 18:10", "kind": "rename", "symbol": "ROP", "new": "BRVN", "date": "2026-12-02"},
    {"published": "2026-11-22 18:30", "kind": "other"},
    {"published": "2026-11-23 16:30", "kind": "rename", "symbol": "PYPL", "new": "PAYP", "date": "2026-11-30"},
    {"published": "2026-11-23 18:05", "kind": "other"},
    {"published": "2026-11-23 20:00", "kind": "index", "index": "Nasdaq-100", "add": "MPWR", "remove": "WBD", "effective": "2026-11-30"},
    {"published": "2026-11-23 20:30", "kind": "other"},
    {"published": "2026-11-24 16:45", "kind": "split", "symbol": "ZS", "phrase": "for", "n": 1, "m": 8, "record": None, "payable": None, "trading": "2026-11-30"},
    {"published": "2026-11-24 17:00", "kind": "rename", "symbol": "MAVN", "new": "NOVX", "date": "2026-11-27"},
    {"published": "2026-11-24 17:15", "kind": "split", "symbol": "PYPL", "phrase": "for", "n": 1, "m": 3, "record": None, "payable": None, "trading": "2026-12-01"},
    {"published": "2026-11-24 17:30", "kind": "dividend", "symbol": "BKR", "amount": "0.12", "ex": "2026-12-02"},
    {"published": "2026-11-24 20:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-07"},
    {"published": "2026-11-24 20:00", "kind": "other"},
    {"published": "2026-11-25 16:05", "kind": "dividend", "symbol": "COST", "amount": "1.30", "ex": "2026-12-04"},
    {"published": "2026-11-25 17:10", "kind": "index", "index": "Nasdaq Biotechnology", "add": "BMRN", "remove": "ULTA", "effective": "2026-11-30"},
    {"published": "2026-11-26 19:00", "kind": "split", "symbol": "MDLZ", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-12-03"},
    {"published": "2026-11-27 18:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-01"},
    {"published": "2026-11-27 18:30", "kind": "split", "symbol": "CCEP", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-11-30", "payable": "2026-12-03", "trading": "2026-12-04"},
    {"published": "2026-11-30 08:00", "kind": "other"},
]
EXPECTED = weekly_drops("003", "2026-12-03 10:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
