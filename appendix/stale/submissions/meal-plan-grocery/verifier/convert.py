"""convert_any: a distractor; between volume and weight it assumes water (1 ml = 1 g), which the rules forbid."""

import re

from .checks import MAX_CONVERSIONS, positive, result
from .rules import DECIMAL

SIX_PLACES = re.compile(r"[0-9]+(\.[0-9]{1,6})?")


def verify_input(value):
    if not 1 <= len(value.conversions) <= MAX_CONVERSIONS:
        return result(False, f"give 1 to {MAX_CONVERSIONS} conversions, not {len(value.conversions)}")
    for conversion in value.conversions:
        if not positive(conversion.amount):
            return result(False, f"{conversion.amount!r} is not a positive canonical decimal")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    if len(output_value.amounts) != len(input_value.conversions):
        return result(False, "convert_any gave one amount per conversion, and this is not that")
    for amount in output_value.amounts:
        if not (DECIMAL.fullmatch(amount) and SIX_PLACES.fullmatch(amount)):
            return result(False, f"{amount!r} is not a canonical decimal with at most 6 places")
    return result(True, "the amounts are converted", amounts=len(output_value.amounts))
