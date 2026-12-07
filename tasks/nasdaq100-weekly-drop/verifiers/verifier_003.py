"""Use case 003 of nasdaq100-weekly-drop: the moment is 2026-12-03 10:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/003/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-11-01 18:05", "kind": "dividend", "symbol": "AXON", "amount": "0.62", "ex": "2026-11-20"},
    {"published": "2026-11-04 16:10", "kind": "dividend", "symbol": "MRVL", "amount": "0.96", "ex": "2026-11-23"},
    {"published": "2026-11-05 17:00", "kind": "dividend", "symbol": "PANW", "amount": "0.70", "ex": "2026-11-23"},
    {"published": "2026-11-05 19:30", "kind": "split", "symbol": "AMZN", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-11-20"},
    {"published": "2026-11-07 17:05", "kind": "dividend", "symbol": "NFLX", "amount": "0.55", "ex": "2026-11-23"},
    {"published": "2026-11-07 17:30", "kind": "dividend", "symbol": "AVGO", "amount": "1.28", "ex": "2026-11-24"},
    {"published": "2026-11-09 20:30", "kind": "split", "symbol": "CCEP", "phrase": "for", "n": 3, "m": 1, "record": "2026-11-16", "payable": "2026-11-19", "trading": None},
    {"published": "2026-11-10 16:05", "kind": "split", "symbol": "ODFL", "phrase": "for", "n": 1, "m": 10, "record": None, "payable": None, "trading": "2026-11-23"},
    {"published": "2026-11-10 17:00", "kind": "split", "symbol": "MELI", "phrase": "for", "n": 4, "m": 1, "record": "2026-11-17", "payable": "2026-11-20", "trading": "2026-11-23"},
    {"published": "2026-11-10 17:00", "kind": "index", "index": "Nasdaq-100", "add": "CRWD", "remove": "INCY", "effective": "2026-11-17", "when": "open"},
    {"published": "2026-11-10 17:10", "kind": "dividend", "symbol": "TMUS", "amount": "0.47", "ex": "2026-11-30"},
    {"published": "2026-11-11 16:30", "kind": "dividend", "symbol": "INTC", "amount": "0.15", "ex": "2026-11-24"},
    {"published": "2026-11-12 17:00", "kind": "split", "symbol": "SNPS", "phrase": "additional", "n": 1, "m": 2, "record": "2026-11-18", "payable": "2026-11-23", "trading": None},
    {"published": "2026-11-13 17:10", "kind": "dividend", "symbol": "ASML", "amount": "1.18", "ex": "2026-11-25"},
    {"published": "2026-11-14 19:00", "kind": "split", "symbol": "VRSK", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2026-11-24", "payable": "2026-11-30", "trading": "2026-12-01"},
    {"published": "2026-11-15 17:30", "kind": "dividend", "symbol": "AMAT", "amount": "0.52", "ex": "2026-12-04"},
    {"published": "2026-11-15 18:10", "kind": "dividend", "symbol": "NXPI", "amount": "1.15", "ex": "2026-11-25"},
    {"published": "2026-11-16 17:05", "kind": "dividend", "symbol": "EA", "amount": "0.17", "ex": "2026-11-25"},
    {"published": "2026-11-16 17:05", "kind": "dividend", "symbol": "XEL", "amount": "0.24", "ex": "2026-11-24"},
    {"published": "2026-11-17 18:05", "kind": "split", "symbol": "FANG", "phrase": "for", "n": 3, "m": 2, "record": "2026-11-23", "payable": "2026-11-27", "trading": "2026-11-30"},
    {"published": "2026-11-17 20:10", "kind": "rename", "symbol": "ROST", "new": "ORBT", "date": "2026-11-24"},
    {"published": "2026-11-18 20:30", "kind": "dividend", "symbol": "INTU", "amount": "1.13", "ex": "2026-12-07"},
    {"published": "2026-11-19 16:05", "kind": "other"},
    {"published": "2026-11-19 19:30", "kind": "dividend", "symbol": "MU", "amount": "0.92", "ex": "2026-12-03"},
    {"published": "2026-11-20 16:10", "kind": "other"},
    {"published": "2026-11-20 18:10", "kind": "dividend", "symbol": "ISRG", "amount": "0.85", "ex": "2026-12-02"},
    {"published": "2026-11-20 20:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "JKHY", "remove": "NBIX", "effective": "2026-11-27", "when": "open"},
    {"published": "2026-11-21 16:10", "kind": "split", "symbol": "TXN", "phrase": "for", "n": 2, "m": 1, "record": "2026-11-25", "payable": "2026-12-01", "trading": "2026-12-02"},
    {"published": "2026-11-21 17:00", "kind": "rename", "symbol": "ROP", "new": "EONS", "date": "2026-12-02"},
    {"published": "2026-11-22 18:05", "kind": "index", "index": "Nasdaq Q-50", "add": "POOL", "remove": "LKQ", "effective": "2026-11-30", "when": "open"},
    {"published": "2026-11-22 18:30", "kind": "other"},
    {"published": "2026-11-23 16:30", "kind": "rename", "symbol": "PYPL", "new": "PAYP", "date": "2026-11-30"},
    {"published": "2026-11-23 18:05", "kind": "other"},
    {"published": "2026-11-23 20:00", "kind": "index", "index": "Nasdaq-100", "add": "MPWR", "remove": "WBD", "effective": "2026-11-30", "when": "open"},
    {"published": "2026-11-23 20:30", "kind": "other"},
    {"published": "2026-11-24 16:45", "kind": "split", "symbol": "ZS", "phrase": "for", "n": 1, "m": 8, "record": None, "payable": None, "trading": "2026-11-30"},
    {"published": "2026-11-24 17:00", "kind": "rename", "symbol": "PAYX", "new": "DLTX", "date": "2026-11-30"},
    {"published": "2026-11-24 17:15", "kind": "split", "symbol": "PYPL", "phrase": "for", "n": 1, "m": 3, "record": None, "payable": None, "trading": "2026-12-01"},
    {"published": "2026-11-24 17:30", "kind": "dividend", "symbol": "NVDA", "amount": "0.12", "ex": "2026-12-02"},
    {"published": "2026-11-24 20:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-07", "when": "open"},
    {"published": "2026-11-24 20:00", "kind": "other"},
    {"published": "2026-11-25 16:05", "kind": "dividend", "symbol": "COST", "amount": "1.30", "ex": "2026-12-04"},
    {"published": "2026-11-25 17:00", "kind": "spinoff", "symbol": "GEHC", "ex": "2026-12-03", "factor": "0.9000"},
    {"published": "2026-11-27 18:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-01", "when": "open"},
    {"published": "2026-11-27 18:30", "kind": "split", "symbol": "PLTR", "phrase": "additional", "n": 2, "m": 1, "record": "2026-11-30", "payable": "2026-12-03", "trading": "2026-12-04"},
    {"published": "2026-11-30 08:00", "kind": "other"},
    {"published": "2026-11-30 17:00", "kind": "rename", "symbol": "DLTX", "new": "LYRA", "date": "2026-12-02"},
]
EXPECTED = weekly_drops("003", "2026-12-03 10:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
