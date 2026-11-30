from decimal import ROUND_HALF_UP, Decimal

from contract import GrowthStatus

from .checks import result
from .fixtures import SCALES, select


def valid_fiscal_year(value):
    return len(value) == 6 and value[:2] == "FY" and all("0" <= digit <= "9" for digit in value[2:])


def valid_calendar_date(value):
    if (
        len(value) != 10
        or value[4] != "-"
        or value[7] != "-"
        or not all("0" <= digit <= "9" for digit in value[:4] + value[5:7] + value[8:])
    ):
        return False
    year, month, day = int(value[:4]), int(value[5:7]), int(value[8:])
    leap_year = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_lengths = (31, 29 if leap_year else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    return year >= 1 and 1 <= month <= 12 and 1 <= day <= month_lengths[month - 1]


def normalized(item):
    return Decimal(item["value"]) * Decimal(SCALES[item["unit_scale"]])


def expected(arguments):
    if (
        not valid_calendar_date(arguments.as_of_date)
        or not valid_fiscal_year(arguments.earlier_year)
        or not valid_fiscal_year(arguments.later_year)
        or arguments.earlier_year >= arguments.later_year
    ):
        return None
    earlier = select(arguments.company, arguments.earlier_year, arguments.as_of_date)
    later = select(arguments.company, arguments.later_year, arguments.as_of_date)
    if earlier is None or later is None or earlier["currency"] != later["currency"]:
        return (GrowthStatus.MISSING_EVIDENCE, "", "", "", "", "", "")
    first, second = normalized(earlier), normalized(later)
    common = (earlier["source_id"], later["source_id"], format(first, "f"), format(second, "f"), earlier["currency"])
    if first <= 0:
        return (GrowthStatus.UNDEFINED_BASE, *common, "")
    growth = ((second - first) / first * Decimal(100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return (GrowthStatus.CALCULATED, *common, format(growth, ".2f"))


def verify_task(arguments, output, reference, workspace):
    wanted = expected(arguments)
    if wanted is None:
        return result(
            False,
            "unsupported input: as_of_date must be a real YYYY-MM-DD calendar date; fiscal years must match "
            "FY followed by four ASCII digits; earlier_year must be less than later_year",
        )
    if output is None:
        return result(False, "missing task submission")
    actual = (
        output.status,
        output.earlier_source_id,
        output.later_source_id,
        output.earlier_value,
        output.later_value,
        output.currency,
        output.growth_percent,
    )
    valid = actual == wanted
    return result(
        valid, "growth result is correct" if valid else "status, selections, normalization, or growth is incorrect"
    )
