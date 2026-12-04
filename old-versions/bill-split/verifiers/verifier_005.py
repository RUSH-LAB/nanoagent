"""Use case 005 of bill-split."""

from shares import check_shares

EXPECTED = {
    "total": "37.15",
    "shares": {
        "Xavi": "12.39",
        "Yan": "12.38",
        "Zoe": "12.38"
    }
}


def check(run):
    return check_shares(run, EXPECTED)
