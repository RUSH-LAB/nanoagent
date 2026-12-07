"""Use case 002 of nasdaq100-weekly-drop: the moment is 2026-11-27 14:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/002/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-10-29 19:05", "kind": "dividend", "symbol": "CSX", "amount": "0.13", "ex": "2026-11-13"},
    {"published": "2026-10-30 17:00", "kind": "dividend", "symbol": "AMGN", "amount": "2.38", "ex": "2026-11-13"},
    {"published": "2026-11-01 17:10", "kind": "dividend", "symbol": "NXPI", "amount": "1.014", "ex": "2026-11-17"},
    {"published": "2026-11-03 20:30", "kind": "index", "index": "Nasdaq-100", "add": "MELI", "remove": "INCY", "effective": "2026-11-11", "when": "open"},
    {"published": "2026-11-05 16:10", "kind": "split", "symbol": "KLAC", "phrase": "additional", "n": 3, "m": 1, "record": "2026-11-12", "payable": "2026-11-19", "trading": None},
    {"published": "2026-11-06 16:10", "kind": "dividend", "symbol": "ADI", "amount": "1.10", "ex": "2026-11-19"},
    {"published": "2026-11-09 20:05", "kind": "dividend", "symbol": "PAYX", "amount": "1.08", "ex": "2026-11-23"},
    {"published": "2026-11-10 20:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-12-07", "when": "open"},
    {"published": "2026-11-11 19:10", "kind": "dividend", "symbol": "AEP", "amount": "0.95", "ex": "2026-11-30"},
    {"published": "2026-11-11 20:10", "kind": "dividend", "symbol": "CTSH", "amount": "0.31", "ex": "2026-11-30"},
    {"published": "2026-11-12 18:05", "kind": "dividend", "symbol": "PEP", "amount": "1.4225", "ex": "2026-11-19"},
    {"published": "2026-11-12 18:10", "kind": "dividend", "symbol": "VRSK", "amount": "0.45", "ex": "2026-11-24"},
    {"published": "2026-11-13 16:05", "kind": "other"},
    {"published": "2026-11-13 18:30", "kind": "other"},
    {"published": "2026-11-13 21:00", "kind": "index", "index": "Nasdaq-100", "add": "DOCU", "remove": "KDP", "effective": "2026-12-21", "when": "open"},
    {"published": "2026-11-14 16:05", "kind": "other"},
    {"published": "2026-11-15 18:10", "kind": "dividend", "symbol": "LIN", "amount": "1.50", "ex": "2026-11-24"},
    {"published": "2026-11-15 18:30", "kind": "other"},
    {"published": "2026-11-15 20:00", "kind": "other"},
    {"published": "2026-11-15 20:00", "kind": "other"},
    {"published": "2026-11-16 19:00", "kind": "dividend", "symbol": "AAPL", "amount": "0.27", "ex": "2026-12-01"},
    {"published": "2026-11-16 20:00", "kind": "index", "index": "Nasdaq-100", "add": "ALNY", "remove": "SBUX", "effective": "2026-11-23", "when": "open"},
    {"published": "2026-11-17 16:05", "kind": "dividend", "symbol": "CSCO", "amount": "0.41", "ex": "2026-11-24"},
    {"published": "2026-11-17 19:00", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-11-24", "when": "open"},
    {"published": "2026-11-18 18:10", "kind": "index", "index": "Nasdaq Biotechnology", "add": "UTHR", "remove": "LKQ", "effective": "2026-11-27", "when": "open"},
    {"published": "2026-11-18 18:30", "kind": "dividend", "symbol": "ROP", "amount": "0.825", "ex": "2026-12-01"},
    {"published": "2026-11-18 20:00", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "SMCI", "remove": "ZM", "effective": "2026-11-23", "when": "open"},
    {"published": "2026-11-19 08:30", "kind": "other"},
    {"published": "2026-11-19 16:05", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "BMRN", "remove": "NBIX", "effective": "2026-11-25", "when": "open"},
    {"published": "2026-11-20 19:30", "kind": "index", "index": "Nasdaq-100", "add": "OKTA", "remove": "DXCM", "effective": "2026-12-14", "when": "open"},
    {"published": "2026-11-20 20:00", "kind": "index", "index": "Nasdaq-100", "add": "TER", "remove": "ODFL", "effective": "2026-11-27", "when": "close"},
]
EXPECTED = weekly_drops("002", "2026-11-27 14:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
