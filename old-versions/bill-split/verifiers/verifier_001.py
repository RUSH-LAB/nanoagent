"""Use case 001 of bill-split."""

from shares import check_shares

EXPECTED = {
    "total": "47.04",
    "shares": {
        "Priya": "14.61",
        "Tom": "14.60",
        "Wes": "17.83"
    }
}


def check(run):
    return check_shares(run, EXPECTED)
