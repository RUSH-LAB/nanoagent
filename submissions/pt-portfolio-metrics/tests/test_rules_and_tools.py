import math

import pytest

from contract import Case, MetricsInput, Status
from plugin import IMPLEMENTATIONS, rules
from plugin.data import CASES
from plugin.tools import get_nav, pin_metrics


def small(navs, rf=0.0, ppy=252):
    rows = [{"date": f"2025-01-{i + 2:02d}", "nav": n} for i, n in enumerate(navs)]
    return {"risk_free_annual": rf, "periods_per_year": ppy, "series": rows}


def test_hand_computed_metrics() -> None:
    # navs 100 -> 110 -> 99: returns +0.10 and -0.10, mean 0, sample std sqrt(0.02)
    case = small([100.0, 110.0, 99.0], rf=0.02)
    exp = rules.expected(case)
    vol = math.sqrt(0.02) * math.sqrt(252)
    assert exp["status"] == "ok"
    assert math.isclose(exp["cumulative_return"], -0.01, abs_tol=1e-12)
    assert math.isclose(exp["max_drawdown"], 99 / 110 - 1, abs_tol=1e-12)
    assert math.isclose(exp["annualized_volatility"], vol, rel_tol=1e-12)
    assert math.isclose(exp["sharpe_ratio"], -0.02 / vol, rel_tol=1e-12)


def test_boundaries() -> None:
    flat = rules.expected(CASES["flat"])
    assert flat["annualized_volatility"] == 0.0 and flat["sharpe_ratio"] is None
    two = rules.expected(CASES["two-rows"])
    assert two["annualized_volatility"] is None and two["sharpe_ratio"] is None
    assert math.isclose(two["cumulative_return"], 0.05)
    assert rules.expected(small([100.0, 101.0, 103.0, 106.0]))["max_drawdown"] == 0.0
    bad = rules.expected(CASES["bad-nav"])
    assert bad["status"] == "invalid-input" and bad["cumulative_return"] is None


@pytest.mark.parametrize(
    "navs", [[100.0], [100.0, 0.0, 101.0], [100.0, -5.0, 101.0], [100.0, float("nan"), 101.0]]
)
def test_invalid_series(navs) -> None:
    assert rules.is_valid(small(navs)) is False


def test_dates_must_strictly_increase() -> None:
    case = small([100.0, 101.0, 102.0])
    case["series"][2]["date"] = case["series"][1]["date"]
    assert rules.is_valid(case) is False
    case["series"][2]["date"] = "2025-1-5"
    assert rules.is_valid(case) is False


def test_tools_return_the_case() -> None:
    assert set(IMPLEMENTATIONS) and len(IMPLEMENTATIONS) == 2
    out = get_nav(MetricsInput(case=Case.MAIN), None)
    assert len(out.series) == 60 and out.summary.n_returns == 59
    assert out.series[0].nav == 100000.0 and out.series[-1].nav == 107057.99
    bad = get_nav(MetricsInput(case=Case.BAD_NAV), None)
    assert bad.summary.cumulative_return is None and bad.summary.n_returns == 2


def test_main_case_numbers_are_stable() -> None:
    exp = pin_metrics(MetricsInput(case=Case.MAIN), None).expected
    assert exp.status == Status.OK
    assert math.isclose(exp.cumulative_return, 0.0705799, abs_tol=1e-6)
    assert math.isclose(exp.annualized_volatility, 0.159597, abs_tol=1e-6)
    assert math.isclose(exp.sharpe_ratio, 1.779631, abs_tol=1e-6)
    assert math.isclose(exp.max_drawdown, -0.037848, abs_tol=1e-6)
