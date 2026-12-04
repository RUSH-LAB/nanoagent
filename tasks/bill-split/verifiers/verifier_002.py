"""Use case 002 of bill-split."""

from shares import check_shares

EXPECTED = {
    "total": "55.01",
    "shares": {
        "Dana": "18.24",
        "Eli": "18.24",
        "Farah": "18.53",
        "Gus": "0.00"
    }
}


def check(run):
    return check_shares(run, EXPECTED)
