"""Use case 004 of bill-split."""

from shares import check_shares

EXPECTED = {
    "total": "143.50",
    "shares": {
        "Ana": "67.42",
        "Ben": "57.32",
        "Cleo": "0.00",
        "Dev": "12.22",
        "Ivy": "6.54"
    }
}


def check(run):
    return check_shares(run, EXPECTED)
