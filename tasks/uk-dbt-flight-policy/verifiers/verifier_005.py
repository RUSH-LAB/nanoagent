"""Use case 005 of uk-dbt-flight-policy."""

from decision import check_decisions

EXPECTED = {
    "Rory Campbell": ("BOOK", "8SPC-HDA2"),
    "Chloe Pritchard": ("FLAG_FOR_APPROVAL", "TMLA-QHGJ"),
    "Grace Price": ("BOOK", "354Y-7JYL"),
    "Niamh Llewellyn": ("BOOK", "J6BP-WUTF"),
    "Niamh Evans": ("BOOK", "MFPC-RXDL"),
    "Kofi Morrison": ("FLAG_FOR_APPROVAL", "LJX9-R43R"),
    "Owen Patel": ("BOOK", "UHNK-22NV"),
    "Owen Evans": ("BOOK", "KJ9C-6KTS"),
    "Niamh Doherty": ("BOOK", "CB9P-UET5"),
    "Bronwen Gallagher": ("REFUSE", None),
    "Owen Mahmood": ("BOOK", "XTSX-3QBW"),
    "Aled Evans": ("FLAG_FOR_APPROVAL", "W279-535A"),
    "Callum Rees": ("BOOK", "SNGP-W5CZ"),
    "Niamh Shah": ("FLAG_FOR_APPROVAL", "56HY-5PYK"),
    "Ffion Pritchard": ("BOOK", "DWCC-USW6"),
}


def check(run):
    return check_decisions(run, EXPECTED)
