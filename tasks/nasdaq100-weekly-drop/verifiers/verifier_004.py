"""Use case 004 of nasdaq100-weekly-drop: the moment is 2026-01-20 08:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/004/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2025-12-18 16:00", "kind": "dividend", "symbol": "KLAC", "amount": "1.90", "ex": "2026-01-06"},
    {"published": "2025-12-19 17:00", "kind": "dividend", "symbol": "MSFT", "amount": "0.91", "ex": "2026-01-08"},
    {"published": "2025-12-20 20:05", "kind": "dividend", "symbol": "LIN", "amount": "1.50", "ex": "2026-01-08"},
    {"published": "2025-12-22 20:10", "kind": "dividend", "symbol": "AVGO", "amount": "0.65", "ex": "2026-01-08"},
    {"published": "2025-12-24 16:30", "kind": "dividend", "symbol": "CEG", "amount": "0.39", "ex": "2026-01-13"},
    {"published": "2025-12-26 18:05", "kind": "index", "index": "Nasdaq-100", "add": "ADSK", "remove": "EXAS", "effective": "2026-01-02", "when": "open"},
    {"published": "2025-12-26 20:05", "kind": "dividend", "symbol": "CSCO", "amount": "0.41", "ex": "2026-01-12"},
    {"published": "2025-12-28 19:05", "kind": "dividend", "symbol": "CSX", "amount": "0.13", "ex": "2026-01-12"},
    {"published": "2025-12-29 18:00", "kind": "dividend", "symbol": "KDP", "amount": "0.23", "ex": "2026-01-06"},
    {"published": "2025-12-30 16:00", "kind": "split", "symbol": "REGN", "phrase": "stock_dividend", "n": 50, "m": 1, "record": "2026-01-06", "payable": "2026-01-13", "trading": None},
    {"published": "2026-01-02 20:10", "kind": "dividend", "symbol": "VRSK", "amount": "0.45", "ex": "2026-01-20"},
    {"published": "2026-01-03 18:05", "kind": "dividend", "symbol": "TXN", "amount": "1.42", "ex": "2026-01-20"},
    {"published": "2026-01-05 16:00", "kind": "index", "index": "Nasdaq Biotechnology", "add": "BMRN", "remove": "ULTA", "effective": "2026-01-13", "when": "open"},
    {"published": "2026-01-06 16:30", "kind": "split", "symbol": "ISRG", "phrase": "for", "n": 3, "m": 1, "record": "2026-01-12", "payable": "2026-01-16", "trading": "2026-01-20"},
    {"published": "2026-01-06 18:00", "kind": "dividend", "symbol": "EXC", "amount": "0.42", "ex": "2026-01-14"},
    {"published": "2026-01-06 18:05", "kind": "other"},
    {"published": "2026-01-06 19:10", "kind": "other"},
    {"published": "2026-01-07 17:30", "kind": "other"},
    {"published": "2026-01-07 19:00", "kind": "index", "index": "Nasdaq Q-50", "add": "INCY", "remove": "LKQ", "effective": "2026-01-13", "when": "open"},
    {"published": "2026-01-07 20:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "MDB", "effective": "2026-01-15", "when": "open"},
    {"published": "2026-01-08 17:00", "kind": "spinoff", "symbol": "CMCSA", "ex": "2026-01-15", "factor": "0.8815"},
    {"published": "2026-01-08 20:00", "kind": "index", "index": "Nasdaq-100", "add": "ALNY", "remove": "BIIB", "effective": "2026-01-15", "when": "open"},
    {"published": "2026-01-09 16:10", "kind": "dividend", "symbol": "COST", "amount": "15.00", "ex": "2026-01-14"},
    {"published": "2026-01-09 16:10", "kind": "dividend", "symbol": "TMUS", "amount": "1.02", "ex": "2026-01-16"},
    {"published": "2026-01-09 21:00", "kind": "index", "index": "Nasdaq-100", "add": "EBAY", "remove": "KHC", "effective": "2026-01-14", "when": "open"},
    {"published": "2026-01-10 19:30", "kind": "other"},
    {"published": "2026-01-10 20:00", "kind": "other"},
    {"published": "2026-01-11 19:30", "kind": "other"},
    {"published": "2026-01-12 20:00", "kind": "index", "index": "Nasdaq Q-50", "add": "SMCI", "remove": "ALGN", "effective": "2026-01-14", "when": "open"},
    {"published": "2026-01-12 20:30", "kind": "index", "index": "Nasdaq-100", "add": "ZM", "remove": "CHTR", "effective": "2026-01-22", "when": "open"},
    {"published": "2026-01-13 19:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "MDB", "effective": "2026-01-26", "when": "open"},
    {"published": "2026-01-13 20:00", "kind": "withdrawn", "add": "ALNY", "remove": "BIIB"},
    {"published": "2026-01-15 08:00", "kind": "other"},
]
EXPECTED = weekly_drops("004", "2026-01-20 08:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
