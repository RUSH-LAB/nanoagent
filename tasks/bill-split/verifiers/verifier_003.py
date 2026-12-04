"""Use case 003 of bill-split."""

from shares import check_shares

EXPECTED = {
    "total": "12.98",
    "shares": {
        "Jo": "0.45",
        "Kim": "12.53"
    }
}


def check(run):
    return check_shares(run, EXPECTED)
