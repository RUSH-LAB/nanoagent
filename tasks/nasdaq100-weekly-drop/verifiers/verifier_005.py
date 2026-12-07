"""Use case 005 of nasdaq100-weekly-drop: the moment is 2026-07-06 07:00, New York time, one of the moments its prompt
could mean, each giving the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

# What each notice in use-cases/files/005/notices.txt says, in the order published (see weekly_drop.py).
NOTICES = [
    {"published": "2026-06-09 16:30", "kind": "index", "index": "Nasdaq-100", "add": "TTD", "remove": "NBIX", "effective": "2026-06-17", "when": "open"},
    {"published": "2026-06-10 17:05", "kind": "dividend", "symbol": "MAR", "amount": "0.67", "ex": "2026-06-25"},
    {"published": "2026-06-12 16:30", "kind": "split", "symbol": "AXON", "phrase": "for", "n": 4, "m": 1, "record": "2026-06-19", "payable": "2026-06-25", "trading": "2026-06-26"},
    {"published": "2026-06-14 17:00", "kind": "dividend", "symbol": "TMUS", "amount": "1.02", "ex": "2026-06-23"},
    {"published": "2026-06-14 18:30", "kind": "dividend", "symbol": "TRI", "amount": "0.595", "ex": "2026-07-02"},
    {"published": "2026-06-16 16:30", "kind": "split", "symbol": "IDXX", "phrase": "additional", "n": 1, "m": 2, "record": "2026-06-19", "payable": "2026-06-26", "trading": None},
    {"published": "2026-06-17 18:05", "kind": "dividend", "symbol": "ADI", "amount": "1.10", "ex": "2026-06-25"},
    {"published": "2026-06-18 17:00", "kind": "spinoff", "symbol": "WBD", "ex": "2026-06-26", "factor": "0.8500"},
    {"published": "2026-06-20 19:05", "kind": "dividend", "symbol": "AMAT", "amount": "0.46", "ex": "2026-06-29"},
    {"published": "2026-06-21 20:05", "kind": "other"},
    {"published": "2026-06-22 16:10", "kind": "other"},
    {"published": "2026-06-22 19:00", "kind": "dividend", "symbol": "SBUX", "amount": "0.62", "ex": "2026-07-06"},
    {"published": "2026-06-22 20:00", "kind": "index", "index": "Nasdaq-100", "add": "TER", "remove": "LIN", "effective": "2026-06-30", "when": "open"},
    {"published": "2026-06-22 20:10", "kind": "index", "index": "Nasdaq Next Generation 100", "add": "INSM", "remove": "ZM", "effective": "2026-06-29", "when": "open"},
    {"published": "2026-06-23 16:00", "kind": "index", "index": "Nasdaq Biotechnology", "add": "BMRN", "remove": "LKQ", "effective": "2026-06-30", "when": "open"},
    {"published": "2026-06-23 16:30", "kind": "rename", "symbol": "APP", "new": "APLN", "date": "2026-06-29"},
    {"published": "2026-06-23 19:30", "kind": "index", "index": "Nasdaq Q-50", "add": "JKHY", "remove": "TSCO", "effective": "2026-07-01", "when": "open"},
    {"published": "2026-06-23 20:00", "kind": "other"},
    {"published": "2026-06-23 20:10", "kind": "other"},
    {"published": "2026-06-23 20:30", "kind": "dividend", "symbol": "CSX", "amount": "0.13", "ex": "2026-07-07"},
    {"published": "2026-06-24 16:30", "kind": "split", "symbol": "INTU", "phrase": "for", "n": 3, "m": 1, "record": "2026-06-25", "payable": "2026-06-29", "trading": "2026-06-30"},
    {"published": "2026-06-24 17:00", "kind": "other"},
    {"published": "2026-06-24 18:05", "kind": "other"},
    {"published": "2026-06-24 20:05", "kind": "dividend", "symbol": "CTSH", "amount": "0.31", "ex": "2026-07-06"},
    {"published": "2026-06-24 20:05", "kind": "dividend", "symbol": "MDLZ", "amount": "0.50", "ex": "2026-07-08"},
    {"published": "2026-06-25 16:05", "kind": "dividend", "symbol": "PEP", "amount": "1.42", "ex": "2026-07-01"},
    {"published": "2026-06-26 16:10", "kind": "dividend", "symbol": "EA", "amount": "0.19", "ex": "2026-07-06"},
    {"published": "2026-06-27 16:00", "kind": "dividend", "symbol": "CSCO", "amount": "0.41", "ex": "2026-07-08"},
    {"published": "2026-06-27 17:05", "kind": "dividend", "symbol": "ADP", "amount": "1.70", "ex": "2026-07-08"},
    {"published": "2026-06-29 16:30", "kind": "split", "symbol": "APLN", "phrase": "additional", "n": 2, "m": 1, "record": "2026-06-30", "payable": "2026-07-01", "trading": None},
    {"published": "2026-06-30 08:00", "kind": "other"},
]
EXPECTED = weekly_drops("005", "2026-07-06 07:00", NOTICES)


def check(run):
    return check_symbols(run, EXPECTED)
