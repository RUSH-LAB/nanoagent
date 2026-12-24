from decimal import ROUND_HALF_UP, Decimal

from contract import Ratio, RatioComponent, RatioStatus

from .checks import result
from .fixtures import SCALES, find


def previous(year):
    if len(year) != 6 or not year.startswith("FY") or not year[2:].isdigit():
        return None
    return f"FY{int(year[2:]) - 1:04d}"


def normalized(item):
    return Decimal(item["value"]) * Decimal(SCALES[item["unit_scale"]])


def component(item):
    return RatioComponent(
        item["metric"], item["fiscal_year"], item["source_id"], format(normalized(item), "f"), item["currency"]
    )


def expected(arguments):
    prior = previous(arguments.fiscal_year)
    if prior is None:
        return None
    if arguments.ratio == Ratio.CURRENT_RATIO:
        rows = [
            find(arguments.company, arguments.fiscal_year, "Current assets"),
            find(arguments.company, arguments.fiscal_year, "Current liabilities"),
        ]
    else:
        rows = [
            find(arguments.company, arguments.fiscal_year, "Net income"),
            find(arguments.company, prior, "Total assets"),
            find(arguments.company, arguments.fiscal_year, "Total assets"),
        ]
    if any(row is None for row in rows) or len({row["currency"] for row in rows}) != 1:
        return (RatioStatus.MISSING_COMPONENTS, [], "")
    components = [component(row) for row in rows]
    values = [normalized(row) for row in rows]
    denominator = values[1] if arguments.ratio == Ratio.CURRENT_RATIO else (values[1] + values[2]) / Decimal(2)
    if denominator <= 0:
        return (RatioStatus.UNDEFINED_DENOMINATOR, components, "")
    raw = values[0] / denominator
    if arguments.ratio == Ratio.RETURN_ON_ASSETS:
        raw *= Decimal(100)
    rounded = raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return (RatioStatus.CALCULATED, components, format(rounded, ".2f"))


def verify_task(arguments, output, reference, workspace):
    wanted = expected(arguments)
    if wanted is None:
        return result(False, "fiscal_year must be FY followed by four digits")
    if output is None:
        return result(False, "missing task submission")
    valid = (output.status, output.components, output.ratio_value) == wanted
    return result(
        valid,
        "ratio evidence and result are correct" if valid else "status, components, citations, or ratio is incorrect",
    )
