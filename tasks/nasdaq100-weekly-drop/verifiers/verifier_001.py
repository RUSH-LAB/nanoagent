"""Use case 001 of nasdaq100-weekly-drop: the moment is 2026-10-17 09:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/001/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-09-17 17:00", "kind": "dividend", "symbol": "IDXX", "amount": "0.35", "ex": "2026-10-06"},
    {"published": "2026-09-22 16:10", "kind": "dividend", "symbol": "INTC", "amount": "1.53", "ex": "2026-10-09"},
    {"published": "2026-09-22 18:05", "kind": "split", "symbol": "CHTR", "phrase": "additional", "n": 1, "m": 2, "record": "2026-10-01", "payable": "2026-10-06", "trading": None},
    {"published": "2026-09-23 18:00", "kind": "dividend", "symbol": "TMUS", "amount": "1.12", "ex": "2026-10-12"},
    {"published": "2026-09-24 16:10", "kind": "dividend", "symbol": "QCOM", "amount": "1.48", "ex": "2026-10-09"},
    {"published": "2026-09-24 18:05", "kind": "split", "symbol": "MCHP", "phrase": "additional", "n": 2, "m": 1, "record": "2026-10-02", "payable": "2026-10-07", "trading": "2026-10-08"},
    {"published": "2026-09-24 19:00", "kind": "dividend", "symbol": "PANW", "amount": "0.82", "ex": "2026-10-07"},
    {"published": "2026-09-25 20:05", "kind": "index", "index": "Nasdaq-100", "add": "DASH", "remove": "ULTA", "effective": "2026-10-01", "when": "open"},
    {"published": "2026-09-26 17:05", "kind": "dividend", "symbol": "PEP", "amount": "1.35", "ex": "2026-10-13"},
    {"published": "2026-09-26 19:00", "kind": "dividend", "symbol": "ORLY", "amount": "0.20", "ex": "2026-10-13"},
    {"published": "2026-09-26 20:05", "kind": "split", "symbol": "DDOG", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-10-06", "payable": "2026-10-09", "trading": "2026-10-12"},
    {"published": "2026-09-27 16:10", "kind": "dividend", "symbol": "MDB", "amount": "1.43", "ex": "2026-10-09"},
    {"published": "2026-09-27 19:05", "kind": "split", "symbol": "AVGO", "phrase": "additional", "n": 1, "m": 1, "record": "2026-10-05", "payable": "2026-10-08", "trading": None},
    {"published": "2026-09-27 20:05", "kind": "dividend", "symbol": "DXCM", "amount": "0.49", "ex": "2026-10-06"},
    {"published": "2026-09-28 16:05", "kind": "split", "symbol": "ARM", "phrase": "for", "n": 2, "m": 1, "record": "2026-10-07", "payable": "2026-10-12", "trading": "2026-10-13"},
    {"published": "2026-09-28 18:10", "kind": "dividend", "symbol": "CCEP", "amount": "1.46", "ex": "2026-10-13"},
    {"published": "2026-09-28 19:30", "kind": "dividend", "symbol": "SHOP", "amount": "1.11", "ex": "2026-10-16"},
    {"published": "2026-09-29 08:00", "kind": "other"},
    {"published": "2026-09-29 16:30", "kind": "rename", "symbol": "LIN", "new": "ALPX", "date": "2026-10-07"},
    {"published": "2026-09-30 16:30", "kind": "split", "symbol": "LULU", "phrase": "additional", "n": 2, "m": 1, "record": "2026-10-02", "payable": "2026-10-09", "trading": None},
    {"published": "2026-09-30 17:05", "kind": "dividend", "symbol": "MSFT", "amount": "1.42", "ex": "2026-10-16"},
    {"published": "2026-10-01 16:05", "kind": "dividend", "symbol": "AAPL", "amount": "0.27", "ex": "2026-10-13"},
    {"published": "2026-10-01 17:00", "kind": "split", "symbol": "CDW", "phrase": "for", "n": 1, "m": 3, "record": None, "payable": None, "trading": "2026-10-09"},
    {"published": "2026-10-02 19:00", "kind": "split", "symbol": "AMD", "phrase": "for", "n": 3, "m": 2, "record": "2026-10-06", "payable": "2026-10-09", "trading": "2026-10-12"},
    {"published": "2026-10-03 18:00", "kind": "split", "symbol": "TXN", "phrase": "for", "n": 3, "m": 1, "record": "2026-10-08", "payable": "2026-10-13", "trading": "2026-10-14"},
    {"published": "2026-10-04 16:05", "kind": "index", "index": "Nasdaq Q-50", "add": "TSCO", "remove": "LKQ", "effective": "2026-10-12", "when": "open"},
    {"published": "2026-10-04 16:10", "kind": "other"},
    {"published": "2026-10-04 17:30", "kind": "other"},
    {"published": "2026-10-04 20:00", "kind": "other"},
    {"published": "2026-10-05 16:00", "kind": "other"},
    {"published": "2026-10-05 16:00", "kind": "other"},
    {"published": "2026-10-05 18:30", "kind": "split", "symbol": "ISRG", "phrase": "stock_dividend", "n": 25, "m": 1, "record": "2026-10-09", "payable": "2026-10-14", "trading": None},
    {"published": "2026-10-05 20:00", "kind": "index", "index": "Nasdaq-100", "add": "WDC", "remove": "CSGP", "effective": "2026-10-12", "when": "open"},
    {"published": "2026-10-05 20:05", "kind": "index", "index": "Nasdaq Q-50", "add": "INSM", "remove": "NTAP", "effective": "2026-10-12", "when": "open"},
    {"published": "2026-10-06 16:00", "kind": "other"},
    {"published": "2026-10-06 18:00", "kind": "index", "index": "Nasdaq-100", "add": "STX", "remove": "BIIB", "effective": "2026-10-19", "when": "open"},
    {"published": "2026-10-06 18:10", "kind": "dividend", "symbol": "ADI", "amount": "0.36", "ex": "2026-10-13"},
    {"published": "2026-10-06 18:30", "kind": "dividend", "symbol": "NXPI", "amount": "0.88", "ex": "2026-10-16"},
    {"published": "2026-10-06 20:30", "kind": "index", "index": "Nasdaq-100", "add": "ALGN", "remove": "ROST", "effective": "2026-10-14", "when": "open"},
    {"published": "2026-10-07 16:15", "kind": "dividend", "symbol": "KDP", "amount": "3.00", "ex": "2026-10-14"},
    {"published": "2026-10-07 16:30", "kind": "split", "symbol": "TTD", "phrase": "for", "n": 2, "m": 1, "record": "2026-10-08", "payable": "2026-10-13", "trading": "2026-10-14"},
    {"published": "2026-10-08 08:00", "kind": "other"},
    {"published": "2026-10-08 16:05", "kind": "rename", "symbol": "MU", "new": "KOVA", "date": "2026-10-13"},
    {"published": "2026-10-08 17:30", "kind": "spinoff", "symbol": "HON", "ex": "2026-10-13", "factor": "0.8420"},
    {"published": "2026-10-08 18:00", "kind": "dividend", "symbol": "COST", "amount": "0.69", "ex": "2026-10-20"},
    {"published": "2026-10-08 18:05", "kind": "split", "symbol": "EA", "phrase": "for", "n": 1, "m": 20, "record": None, "payable": None, "trading": "2026-10-19"},
    {"published": "2026-10-09 16:00", "kind": "rename", "symbol": "NVDA", "new": "HXLN", "date": "2026-10-15"},
    {"published": "2026-10-09 16:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "BMRN", "remove": "POOL", "effective": "2026-10-14", "when": "open"},
    {"published": "2026-10-09 18:00", "kind": "withdrawn", "add": "ALGN", "remove": "ROST"},
    {"published": "2026-10-09 20:00", "kind": "index", "index": "Nasdaq-100", "add": "EBAY", "remove": "VRTX", "effective": "2026-10-16", "when": "close"},
    {"published": "2026-10-12 19:05", "kind": "dividend", "symbol": "SBUX", "amount": "0.71", "ex": "2026-10-19"},
]
EXPECTED = weekly_drops("001", "2026-10-17 09:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
