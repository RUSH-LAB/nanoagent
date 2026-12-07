"""Use case 001 of nasdaq100-weekly-drop: the moment is 2026-10-17 09:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/001/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-09-19 17:10", "kind": "dividend", "symbol": "CEG", "amount": "0.39", "ex": "2026-10-07"},
    {"published": "2026-09-20 19:30", "kind": "dividend", "symbol": "AMGN", "amount": "2.38", "ex": "2026-10-06"},
    {"published": "2026-09-20 20:00", "kind": "dividend", "symbol": "NVDA", "amount": "0.01", "ex": "2026-10-07"},
    {"published": "2026-09-23 17:30", "kind": "dividend", "symbol": "NXPI", "amount": "1.014", "ex": "2026-10-05"},
    {"published": "2026-09-24 17:00", "kind": "split", "symbol": "KLAC", "phrase": "for", "n": 3, "m": 1, "record": "2026-10-02", "payable": "2026-10-08", "trading": "2026-10-09"},
    {"published": "2026-09-25 16:30", "kind": "dividend", "symbol": "MDLZ", "amount": "0.50", "ex": "2026-10-06"},
    {"published": "2026-09-26 19:00", "kind": "index", "index": "Nasdaq-100", "add": "VRSK", "remove": "ULTA", "effective": "2026-10-01", "when": "open"},
    {"published": "2026-09-26 19:10", "kind": "dividend", "symbol": "ADI", "amount": "1.10", "ex": "2026-10-13"},
    {"published": "2026-09-29 08:00", "kind": "other"},
    {"published": "2026-09-29 16:05", "kind": "dividend", "symbol": "CTSH", "amount": "0.31", "ex": "2026-10-19"},
    {"published": "2026-09-30 16:30", "kind": "split", "symbol": "BKNG", "phrase": "additional", "n": 2, "m": 1, "record": "2026-10-02", "payable": "2026-10-09", "trading": None},
    {"published": "2026-10-01 16:05", "kind": "dividend", "symbol": "AAPL", "amount": "0.27", "ex": "2026-10-13"},
    {"published": "2026-10-03 16:00", "kind": "dividend", "symbol": "AEP", "amount": "0.95", "ex": "2026-10-21"},
    {"published": "2026-10-03 16:00", "kind": "other"},
    {"published": "2026-10-04 20:00", "kind": "other"},
    {"published": "2026-10-05 20:00", "kind": "index", "index": "Nasdaq-100", "add": "WDC", "remove": "CSGP", "effective": "2026-10-12", "when": "open"},
    {"published": "2026-10-05 20:05", "kind": "index", "index": "Nasdaq Q-50", "add": "INSM", "remove": "NTAP", "effective": "2026-10-12", "when": "open"},
    {"published": "2026-10-06 17:00", "kind": "dividend", "symbol": "AVGO", "amount": "0.65", "ex": "2026-10-19"},
    {"published": "2026-10-06 18:00", "kind": "index", "index": "Nasdaq-100", "add": "STX", "remove": "BIIB", "effective": "2026-10-19", "when": "open"},
    {"published": "2026-10-06 20:30", "kind": "index", "index": "Nasdaq-100", "add": "ALGN", "remove": "ROST", "effective": "2026-10-14", "when": "open"},
    {"published": "2026-10-07 16:15", "kind": "dividend", "symbol": "COST", "amount": "15.00", "ex": "2026-10-14"},
    {"published": "2026-10-07 16:30", "kind": "split", "symbol": "MELI", "phrase": "for", "n": 2, "m": 1, "record": "2026-10-08", "payable": "2026-10-13", "trading": "2026-10-14"},
    {"published": "2026-10-07 16:30", "kind": "dividend", "symbol": "FANG", "amount": "1.00", "ex": "2026-10-21"},
    {"published": "2026-10-07 18:05", "kind": "dividend", "symbol": "PEP", "amount": "1.4225", "ex": "2026-10-20"},
    {"published": "2026-10-07 20:05", "kind": "other"},
    {"published": "2026-10-08 08:00", "kind": "other"},
    {"published": "2026-10-08 17:30", "kind": "spinoff", "symbol": "HON", "ex": "2026-10-13", "factor": "0.8420"},
    {"published": "2026-10-08 18:10", "kind": "other"},
    {"published": "2026-10-08 20:05", "kind": "other"},
    {"published": "2026-10-08 20:10", "kind": "other"},
    {"published": "2026-10-09 18:00", "kind": "withdrawn", "add": "ALGN", "remove": "ROST"},
    {"published": "2026-10-09 18:30", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "INCY", "remove": "BMRN", "effective": "2026-10-14", "when": "open"},
    {"published": "2026-10-09 19:10", "kind": "dividend", "symbol": "TXN", "amount": "1.42", "ex": "2026-10-20"},
    {"published": "2026-10-09 20:00", "kind": "index", "index": "Nasdaq-100", "add": "EBAY", "remove": "VRTX", "effective": "2026-10-16", "when": "close"},
    {"published": "2026-10-10 20:00", "kind": "index", "index": "Nasdaq Q-50", "add": "JKHY", "remove": "UTHR", "effective": "2026-10-16", "when": "open"},
]
EXPECTED = weekly_drops("001", "2026-10-17 09:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
