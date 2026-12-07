"""The student's contract.py, cut to the one type the copied solver uses."""

from enum import Enum


class Status(Enum):
    CONVERTED = "converted"
    INVALID_AMOUNT = "invalid_amount"
    NO_SUCH_CURRENCY = "no_such_currency"
    AMBIGUOUS_CURRENCY = "ambiguous_currency"
    INVALID_DATE = "invalid_date"
    DATE_OUT_OF_RANGE = "date_out_of_range"
    NO_RATE = "no_rate"
