"""Use case 010 of currency-exchange: a Budapest hotel's invoice email, its total in forint converted to pounds at the
rates of the departure day, a Sunday."""

import re
from email import message_from_bytes, policy
from pathlib import Path

from rates import check_conversion, conversion

INVOICE = Path(__file__).resolve().parent.parent / "use-cases/files/010/Your invoice - Szirom Residence.eml"


def invoice(path):
    """The invoice's total in forint (digits grouped by spaces) and its departure day, YYYY-MM-DD."""
    body = message_from_bytes(path.read_bytes(), policy=policy.default).get_content()
    total = re.search(r"^Total\s+([0-9][0-9 ]*[0-9])\s*$", body, re.M).group(1).replace(" ", "")
    year, month, day = re.search(r"^Departure: ([0-9]{4})\.([0-9]{2})\.([0-9]{2})\.", body, re.M).groups()
    return total, f"{year}-{month}-{day}"


AMOUNT, DATE = invoice(INVOICE)
EXPECTED = conversion(AMOUNT, "HUF", "GBP", DATE)


def check(run):
    return check_conversion(run, EXPECTED)
