"""Use case 004 of uk-dbt-flight-policy."""

from decision import check_decisions

EXPECTED = {
    "Callum Iqbal": ("BOOK", "Y2QZ-CPD6"),
    "Amelia Owusu": ("FLAG_FOR_APPROVAL", "J7RJ-V9YP"),
    "Nikhil Bhatt": ("BOOK", "QACM-CYPJ"),
    "Arjun Hussain": ("FLAG_FOR_APPROVAL", "CX6D-8P5G"),
    "Lucy Duffy": ("BOOK", "52HJ-9APS"),
    "Aled Rees": ("REFUSE", None),
    "Ffion Sutherland": ("BOOK", "YFLE-VE35"),
    "Ffion Mensah": ("FLAG_FOR_APPROVAL", "Y8XW-YJNY"),
    "Ravi Fraser": ("BOOK", "RZXQ-GDTW"),
    "Bronwen Mahmood": ("FLAG_FOR_APPROVAL", "GU4E-92KY"),
    "Stuart Kerr": ("BOOK", "U2Q7-VJBJ"),
    "Freya Hussain": ("BOOK", "VTAX-KDXW"),
    "Freya Baird": ("BOOK", "7VGN-RML2"),
    "Sian Lindsay": ("BOOK", "RJWS-ABLK"),
    "Leah McAllister": ("BOOK", "VAU5-WPW5"),
}


def check(run):
    return check_decisions(run, EXPECTED)
