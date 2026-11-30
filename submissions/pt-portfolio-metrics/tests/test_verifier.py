import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, Case, MetricsInput, MetricsOutput, Task, Tool
from plugin.tools import get_nav, pin_metrics


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(arguments: dict, output: dict, reference) -> dict:
    given, made = TASKS[Task.COMPUTE_METRICS]
    return verifier.verify_task("compute-metrics", build_output(arguments, given), build_output(output, made), reference, "ws")


def pinned(case: str):
    return pin_metrics(MetricsInput(case=Case(case)), None)


def perfect(case: str) -> dict:
    return plain_output(pinned(case).expected)


def failed(verdict: dict) -> set:
    return {c["name"] for c in verdict["details"]["checks"] if not c["ok"]}


@pytest.mark.parametrize("case", ["main", "flat", "two-rows", "bad-nav"])
def test_the_answer_key_passes_in_every_case(case: str) -> None:
    verdict = verify_task({"case": case}, perfect(case), pinned(case))
    assert verdict["valid"] is True and verdict["score"] == 1.0


@pytest.mark.parametrize("field", ["cumulative_return", "annualized_volatility", "sharpe_ratio", "max_drawdown"])
def test_a_wrong_metric_is_named(field: str) -> None:
    out = perfect("main") | {field: perfect("main")[field] + 0.01}
    verdict = verify_task({"case": "main"}, out, pinned("main"))
    assert verdict["valid"] is False and failed(verdict) >= {field}


def test_tolerance_boundary() -> None:
    out = perfect("main")
    assert verify_task({"case": "main"}, out | {"sharpe_ratio": out["sharpe_ratio"] + 5e-5}, pinned("main"))["valid"]
    assert not verify_task({"case": "main"}, out | {"sharpe_ratio": out["sharpe_ratio"] + 2e-4}, pinned("main"))["valid"]


def test_positive_drawdown_is_caught() -> None:
    out = perfect("main")
    verdict = verify_task({"case": "main"}, out | {"max_drawdown": abs(out["max_drawdown"])}, pinned("main"))
    assert failed(verdict) == {"max_drawdown", "drawdown-range"}


def test_flat_series_sharpe_must_be_null_not_zero() -> None:
    out = perfect("flat")
    assert out["sharpe_ratio"] is None and out["annualized_volatility"] == 0.0
    verdict = verify_task({"case": "flat"}, out | {"sharpe_ratio": 0.0}, pinned("flat"))
    assert failed(verdict) == {"sharpe_ratio"}


def test_two_rows_volatility_must_be_null() -> None:
    verdict = verify_task({"case": "two-rows"}, perfect("two-rows") | {"annualized_volatility": 0.0}, pinned("two-rows"))
    assert failed(verdict) == {"annualized_volatility"}


def test_an_invalid_series_must_be_refused_not_computed() -> None:
    out = perfect("bad-nav")
    assert out["status"] == "invalid-input" and out["cumulative_return"] is None
    computed = out | {"status": "ok", "cumulative_return": 0.01, "max_drawdown": 0.0}
    verdict = verify_task({"case": "bad-nav"}, computed, pinned("bad-nav"))
    assert "status" in failed(verdict) and "cumulative_return" in failed(verdict)


def test_a_valid_series_reported_invalid_fails() -> None:
    out = {"case": "main", "status": "invalid-input", "cumulative_return": None, "annualized_volatility": None,
           "sharpe_ratio": None, "max_drawdown": None}
    assert "status" in failed(verify_task({"case": "main"}, out, pinned("main")))


def test_a_report_for_another_case_fails() -> None:
    verdict = verify_task({"case": "main"}, perfect("flat"), pinned("main"))
    assert "case" in failed(verdict)


def test_null_for_a_defined_metric_fails() -> None:
    verdict = verify_task({"case": "main"}, perfect("main") | {"sharpe_ratio": None}, pinned("main"))
    assert failed(verdict) == {"sharpe_ratio"}


@pytest.mark.parametrize(
    "bad",
    [
        {"sharpe_ratio": "1.78"},  # a string is not a number
        {"status": "done"},  # not a Status member
        {"case": "weekly"},  # not a Case member
    ],
)
def test_malformed_outputs_cannot_even_be_built(bad: dict) -> None:
    with pytest.raises(Exception):  # noqa: B017 - the sandbox refuses a value of the wrong type
        build_output(perfect("main") | bad, MetricsOutput)


def test_a_missing_field_cannot_be_built() -> None:
    out = perfect("main")
    del out["sharpe_ratio"]
    with pytest.raises(Exception):  # noqa: B017
        build_output(out, MetricsOutput)


def test_tool_checks() -> None:
    given = MetricsInput(case=Case.MAIN)
    assert verifier.verify_input("get_nav", given)["valid"] is True
    assert verifier.verify_output("get_nav", given, get_nav(given, None), "ws")["valid"] is True
    other = get_nav(MetricsInput(case=Case.FLAT), None)
    assert verifier.verify_output("get_nav", given, other, "ws")["valid"] is False
    assert verifier.verify_output("pin_metrics", given, pinned("main"), "ws")["valid"] is True
    assert verifier.verify_output("pin_metrics", given, pinned("flat"), "ws")["valid"] is False


def test_every_tool_has_input_and_output_checks() -> None:
    assert set(TOOLS) == {Tool.GET_NAV, Tool.PIN_METRICS}
    assert set(verifier.tools.INPUT_CHECKS) == set(TOOLS) == set(verifier.tools.OUTPUT_CHECKS)
