"""Use case 002 of uk-dbt-flight-policy."""

from decision import check_decisions

EXPECTED = {
    "Bronwen Iqbal": ("BOOK", "3ZDW-MRB6"),
    "Niamh Nolan": ("BOOK", "ZUZP-4ZHX"),
    "Aled Lindsay": ("FLAG_FOR_APPROVAL", "CLJ9-T7KJ"),
    "Chloe Chowdhury": ("BOOK", "T753-2MAC"),
    "Tariq Sutherland": ("FLAG_FOR_APPROVAL", "4VQ6-BLQP"),
    "Sian Morrison": ("BOOK", "FZG6-WKK7"),
    "Stuart Achebe": ("BOOK", "UWW6-T4NC"),
    "Yusuf Mensah": ("BOOK", "B2MV-L5SP"),
    "Megan Quinn": ("BOOK", "74PU-RLAC"),
    "Maya Sutherland": ("BOOK", "83J4-97XP"),
    "Kwame Kaur": ("FLAG_FOR_APPROVAL", "6ZC9-UPTT"),
    "Owen Price": ("BOOK", "C5AX-JW2M"),
    "Sian Campbell": ("REFUSE", None),
    "Isla Sutherland": ("FLAG_FOR_APPROVAL", "96G2-QW3A"),
    "Maya Morrison": ("BOOK", "365C-CGDB"),
}


def check(run):
    return check_decisions(run, EXPECTED)
