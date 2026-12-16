"""The submission's covenant screen (verifier/screen.py and contract.py's enums), unchanged but for where the
facts come from: `find` looks in the rows given, the borrowers' figures, instead of the bundled fixtures."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum

SCALES = {"thousand": "1000", "million": "1000000"}


class Classification(Enum):
    PASS = "pass"
    FAIL = "fail"
    INSUFFICIENT_DATA = "insufficient_data"


class CovenantStatus(Enum):
    PASS = "pass"
    FAIL = "fail"
    UNEVALUABLE = "unevaluable"


class Reason(Enum):
    LEVERAGE_EXCEEDS_MAXIMUM = "leverage_exceeds_maximum"
    COVERAGE_BELOW_MINIMUM = "coverage_below_minimum"
    MISSING_DEBT = "missing_debt"
    MISSING_EBITDA = "missing_ebitda"
    NONPOSITIVE_EBITDA = "nonpositive_ebitda"
    MISSING_EBIT = "missing_ebit"
    MISSING_INTEREST_EXPENSE = "missing_interest_expense"
    NONPOSITIVE_INTEREST_EXPENSE = "nonpositive_interest_expense"


@dataclass
class CompanyScreen:
    company: str
    classification: Classification
    leverage_status: CovenantStatus
    leverage_ratio: str
    leverage_source_ids: list[str]
    coverage_status: CovenantStatus
    interest_coverage_ratio: str
    coverage_source_ids: list[str]
    reasons: list[Reason]


def find(rows, company, year, metric):
    for row in rows:
        if row["company"] == company and row["fiscal_year"] == year and row["metric"] == metric:
            return row
    return None


def value(row):
    return Decimal(row["value"]) * Decimal(SCALES[row["unit_scale"]])


def sources(rows):
    return [row["source_id"] for row in rows if row is not None]


def display(ratio):
    return format(ratio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), ".2f")


def company_screen(rows, company, year, maximum, minimum):
    debt, ebitda = find(rows, company, year, "Debt"), find(rows, company, year, "EBITDA")
    ebit, interest = find(rows, company, year, "EBIT"), find(rows, company, year, "Interest expense")
    reasons = []
    if debt is None:
        leverage_status, leverage_ratio = CovenantStatus.UNEVALUABLE, ""
        reasons.append(Reason.MISSING_DEBT)
    elif ebitda is None:
        leverage_status, leverage_ratio = CovenantStatus.UNEVALUABLE, ""
        reasons.append(Reason.MISSING_EBITDA)
    elif value(ebitda) <= 0:
        leverage_status, leverage_ratio = CovenantStatus.UNEVALUABLE, ""
        reasons.append(Reason.NONPOSITIVE_EBITDA)
    else:
        raw = value(debt) / value(ebitda)
        leverage_status = CovenantStatus.PASS if raw <= maximum else CovenantStatus.FAIL
        leverage_ratio = display(raw)
        if leverage_status == CovenantStatus.FAIL:
            reasons.append(Reason.LEVERAGE_EXCEEDS_MAXIMUM)
    if ebit is None:
        coverage_status, coverage_ratio = CovenantStatus.UNEVALUABLE, ""
        reasons.append(Reason.MISSING_EBIT)
    elif interest is None:
        coverage_status, coverage_ratio = CovenantStatus.UNEVALUABLE, ""
        reasons.append(Reason.MISSING_INTEREST_EXPENSE)
    elif value(interest) <= 0:
        coverage_status, coverage_ratio = CovenantStatus.UNEVALUABLE, ""
        reasons.append(Reason.NONPOSITIVE_INTEREST_EXPENSE)
    else:
        raw = value(ebit) / value(interest)
        coverage_status = CovenantStatus.PASS if raw >= minimum else CovenantStatus.FAIL
        coverage_ratio = display(raw)
        if coverage_status == CovenantStatus.FAIL:
            reasons.append(Reason.COVERAGE_BELOW_MINIMUM)
    statuses = (leverage_status, coverage_status)
    classification = (
        Classification.FAIL
        if CovenantStatus.FAIL in statuses
        else Classification.INSUFFICIENT_DATA
        if CovenantStatus.UNEVALUABLE in statuses
        else Classification.PASS
    )
    return CompanyScreen(
        company,
        classification,
        leverage_status,
        leverage_ratio,
        sources([debt, ebitda]),
        coverage_status,
        coverage_ratio,
        sources([ebit, interest]),
        reasons,
    )
