"""Use case 003 of uk-dbt-flight-policy."""

from decision import check_decisions

EXPECTED = {
    "Stuart Mahmood": ("BOOK", "944J-SH3E"),
    "Freya Owusu": ("FLAG_FOR_APPROVAL", "4SMS-R93J"),
    "Megan Kaur": ("BOOK", "TUVW-DE6K"),
    "Aled Kaur": ("BOOK", "GGZ5-G4XG"),
    "Hamish Kaur": ("BOOK", "M94C-3KH5"),
    "Ravi Chowdhury": ("BOOK", "9RKK-XHS9"),
    "Ewan Kaur": ("BOOK", "9UHC-5A8S"),
    "Sian McAllister": ("FLAG_FOR_APPROVAL", "3GF6-59RG"),
    "Grace Quinn": ("BOOK", "8YQS-EP3Y"),
    "Aled Llewellyn": ("BOOK", "HMUN-YS6P"),
    "Anya Sutherland": ("FLAG_FOR_APPROVAL", "3NXW-H4MT"),
    "Arjun Price": ("BOOK", "6RJ6-S65Z"),
    "Orla Chowdhury": ("FLAG_FOR_APPROVAL", "JA7U-2HTU"),
    "Eilidh Lindsay": ("BOOK", "Z2SD-2KZ3"),
    "Ravi Iqbal": ("REFUSE", None),
}


def check(run):
    return check_decisions(run, EXPECTED)
