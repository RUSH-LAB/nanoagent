"""Use case 001 of uk-dbt-flight-policy."""

from decision import check_decisions

EXPECTED = {
    "Sian Rees": ("BOOK", "LTVZ-U7YX"),
    "Ffion Mahmood": ("BOOK", "6JVR-A9V3"),
    "Anya Lindsay": ("FLAG_FOR_APPROVAL", "DTAQ-JJAK"),
    "Maya Murray": ("REFUSE", None),
    "Eilidh Campbell": ("FLAG_FOR_APPROVAL", "5PYX-KEPC"),
    "Declan Sutherland": ("BOOK", "3AQG-SC7T"),
    "Isla Murray": ("BOOK", "AYU2-D4MP"),
    "Maya Campbell": ("FLAG_FOR_APPROVAL", "R5VJ-TPQX"),
    "Callum Kerr": ("BOOK", "DZ4V-Z9H5"),
    "Rory Duffy": ("BOOK", "4XJJ-C9G3"),
    "Owen Kerr": ("FLAG_FOR_APPROVAL", "GXUD-J3NK"),
    "Arjun Ritchie": ("BOOK", "V2X5-7RQR"),
    "Declan Quinn": ("BOOK", "FD5W-9H7H"),
    "Imran Morrison": ("BOOK", "SN84-UH54"),
    "Stuart Morrison": ("BOOK", "DBFE-PBRC"),
}


def check(run):
    return check_decisions(run, EXPECTED)
