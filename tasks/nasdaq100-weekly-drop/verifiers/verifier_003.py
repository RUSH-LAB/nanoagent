"""Use case 003 of nasdaq100-weekly-drop: the moment is 2026-12-03 10:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/003/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-11-01 17:30", "kind": "dividend", "symbol": "NXPI", "amount": "1.014", "ex": "2026-11-19"},
    {"published": "2026-11-02 17:00", "kind": "dividend", "symbol": "EA", "amount": "0.19", "ex": "2026-11-20"},
    {"published": "2026-11-04 19:05", "kind": "dividend", "symbol": "ROST", "amount": "0.405", "ex": "2026-11-23"},
    {"published": "2026-11-05 20:30", "kind": "dividend", "symbol": "MSFT", "amount": "0.91", "ex": "2026-11-24"},
    {"published": "2026-11-10 17:00", "kind": "index", "index": "Nasdaq-100", "add": "FAST", "remove": "INCY", "effective": "2026-11-17", "when": "open"},
    {"published": "2026-11-15 18:30", "kind": "dividend", "symbol": "GOOG", "amount": "0.21", "ex": "2026-12-04"},
    {"published": "2026-11-16 16:10", "kind": "dividend", "symbol": "FANG", "amount": "1.00", "ex": "2026-12-02"},
    {"published": "2026-11-17 16:45", "kind": "split", "symbol": "MELI", "phrase": "for", "n": 5, "m": 1, "record": "2026-11-23", "payable": "2026-11-27", "trading": "2026-11-30"},
    {"published": "2026-11-18 18:30", "kind": "dividend", "symbol": "META", "amount": "0.525", "ex": "2026-11-30"},
    {"published": "2026-11-20 17:00", "kind": "dividend", "symbol": "TRI", "amount": "0.595", "ex": "2026-11-30"},
    {"published": "2026-11-20 17:15", "kind": "split", "symbol": "BKNG", "phrase": "for", "n": 10, "m": 1, "record": "2026-11-24", "payable": "2026-11-30", "trading": "2026-12-01"},
    {"published": "2026-11-20 18:05", "kind": "dividend", "symbol": "EXC", "amount": "0.42", "ex": "2026-12-04"},
    {"published": "2026-11-21 17:10", "kind": "index", "index": "Nasdaq Q-50", "add": "NBIX", "remove": "POOL", "effective": "2026-11-27", "when": "open"},
    {"published": "2026-11-21 17:30", "kind": "index", "index": "Nasdaq Biotechnology", "add": "EXAS", "remove": "JKHY", "effective": "2026-11-30", "when": "open"},
    {"published": "2026-11-22 19:05", "kind": "other"},
    {"published": "2026-11-22 20:05", "kind": "other"},
    {"published": "2026-11-23 16:30", "kind": "rename", "symbol": "BKNG", "new": "BOOK", "date": "2026-11-30"},
    {"published": "2026-11-23 17:10", "kind": "dividend", "symbol": "XEL", "amount": "0.57", "ex": "2026-12-03"},
    {"published": "2026-11-23 18:05", "kind": "other"},
    {"published": "2026-11-23 19:00", "kind": "dividend", "symbol": "CTAS", "amount": "0.45", "ex": "2026-12-01"},
    {"published": "2026-11-23 19:00", "kind": "other"},
    {"published": "2026-11-23 20:00", "kind": "index", "index": "Nasdaq-100", "add": "MPWR", "remove": "WBD", "effective": "2026-11-30", "when": "open"},
    {"published": "2026-11-23 20:10", "kind": "other"},
    {"published": "2026-11-24 19:00", "kind": "other"},
    {"published": "2026-11-24 20:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-07", "when": "open"},
    {"published": "2026-11-25 16:05", "kind": "dividend", "symbol": "COST", "amount": "1.30", "ex": "2026-12-04"},
    {"published": "2026-11-25 17:00", "kind": "spinoff", "symbol": "KHC", "ex": "2026-12-03", "factor": "0.9000"},
    {"published": "2026-11-27 18:00", "kind": "index", "index": "Nasdaq-100", "add": "NTAP", "remove": "MAR", "effective": "2026-12-01", "when": "open"},
    {"published": "2026-11-30 08:00", "kind": "other"},
    {"published": "2026-11-30 16:05", "kind": "dividend", "symbol": "MDLZ", "amount": "0.50", "ex": "2026-12-07"},
]
EXPECTED = weekly_drops("003", "2026-12-03 10:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
