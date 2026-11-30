"""The two tools: get_nav (what the agent sees) and pin_metrics (the answer key, out of the agent's sight)."""

from pathlib import Path

from contract import Case, MetricsInput, MetricsOutput, NavOutput, NavRow, NavSummary, PinOutput, Status
from plugin import rules
from plugin.data import CASES


def get_nav(given: MetricsInput, workspace: Path) -> NavOutput:
    case = CASES[given.case.value]
    return NavOutput(
        case=given.case,
        risk_free_annual=case["risk_free_annual"],
        periods_per_year=case["periods_per_year"],
        series=[NavRow(date=row["date"], nav=row["nav"]) for row in case["series"]],
        summary=NavSummary(**rules.summary(case)),
    )


def pin_metrics(given: MetricsInput, workspace: Path) -> PinOutput:
    answer = rules.expected(CASES[given.case.value])
    answer["status"] = Status(answer["status"])
    return PinOutput(case=given.case, expected=MetricsOutput(case=given.case, **answer))


__all__ = ["Case", "get_nav", "pin_metrics"]
