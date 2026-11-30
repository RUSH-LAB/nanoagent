import pytest
from slimconfig import build_output

import verifier
from contract import TASKS, TOOLS, AllocateInput, AllocationOutput, Case, Task, Tool
from plugin import rules
from plugin.data import CASES
from plugin.tools import get_universe, pin_optimum


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(arguments: dict, output: dict, reference) -> dict:
    given, made = TASKS[Task.ALLOCATE_PORTFOLIO]
    return verifier.verify_task("allocate-portfolio", build_output(arguments, given), build_output(output, made), reference, "ws")


def pinned(case: str):
    return pin_optimum(AllocateInput(case=Case(case)), None)


def optimal(case: str) -> dict:
    answer = rules.best(CASES[case])
    if answer is None:
        return {"case": case, "status": "invalid-input", "weights": {}, "cash": None}
    return {"case": case, "status": "ok", "weights": answer[0], "cash": answer[1]}


def failed(verdict: dict) -> set:
    return {c["name"] for c in verdict["details"]["checks"] if not c["ok"]}


@pytest.mark.parametrize("case", ["conservative", "moderate", "aggressive", "all-negative", "bad-limits"])
def test_the_optimal_answer_passes(case: str) -> None:
    verdict = verify_task({"case": case}, optimal(case), pinned(case))
    assert verdict["valid"] is True and verdict["score"] == 1.0


def test_a_different_optimal_allocation_also_passes() -> None:
    # Moderate: swapping EEE (0.40) for nothing else cannot beat the optimum, but a tie must pass.
    out = optimal("moderate")
    assert out["weights"]["AAA"] == pytest.approx(0.2)
    out["weights"] = dict(reversed(list(out["weights"].items())))  # same allocation, another order
    assert verify_task({"case": "moderate"}, out, pinned("moderate"))["valid"] is True


def test_feasible_but_poor_fails_only_the_objective() -> None:
    out = {"case": "moderate", "status": "ok", "weights": {"AAA": 0.10}, "cash": 0.90}
    verdict = verify_task({"case": "moderate"}, out, pinned("moderate"))
    assert failed(verdict) == {"objective-is-optimal"} and "0.092" in verdict["message"] + str(verdict["details"])


def test_position_cap_violation() -> None:
    out = optimal("moderate")
    out["weights"]["AAA"] += 0.05
    out["cash"] -= 0.05
    assert "max-position" in failed(verify_task({"case": "moderate"}, out, pinned("moderate")))


def test_sector_cap_violation() -> None:
    out = {"case": "aggressive", "status": "ok", "weights": {"AAA": 0.30, "BBB": 0.30, "CCC": 0.10}, "cash": 0.30}
    assert "max-sector" in failed(verify_task({"case": "aggressive"}, out, pinned("aggressive")))


def test_cash_floor_violation() -> None:
    out = optimal("conservative")
    out["weights"]["JJJ"] = 0.10  # invests 90%, but the floor is 20% cash
    out["cash"] = 0.10
    assert "min-cash" in failed(verify_task({"case": "conservative"}, out, pinned("conservative")))


def test_weights_and_cash_must_add_up_to_one() -> None:
    out = optimal("moderate")
    out["cash"] += 0.05
    assert failed(verify_task({"case": "moderate"}, out, pinned("moderate"))) == {"weights-plus-cash-is-one"}


def test_short_positions_and_unknown_tickers() -> None:
    out = optimal("moderate")
    out["weights"]["HHH"] = -0.05
    out["cash"] += 0.05
    assert "no-short-positions" in failed(verify_task({"case": "moderate"}, out, pinned("moderate")))
    out = optimal("moderate")
    out["weights"]["ZZZ"] = 0.01
    assert "tickers-in-universe" in failed(verify_task({"case": "moderate"}, out, pinned("moderate")))


def test_holding_a_negative_score_stock_is_not_optimal() -> None:
    out = {"case": "all-negative", "status": "ok", "weights": {"AAA": 0.2}, "cash": 0.8}
    assert "objective-is-optimal" in failed(verify_task({"case": "all-negative"}, out, pinned("all-negative")))


def test_an_invalid_case_must_be_refused() -> None:
    computed = {"case": "bad-limits", "status": "ok", "weights": {"AAA": 0.2}, "cash": 0.8}
    verdict = verify_task({"case": "bad-limits"}, computed, pinned("bad-limits"))
    assert "status" in failed(verdict)
    refused_with_weights = optimal("bad-limits") | {"weights": {"AAA": 0.2}}
    assert "nothing-allocated" in failed(verify_task({"case": "bad-limits"}, refused_with_weights, pinned("bad-limits")))


def test_a_valid_case_reported_invalid_fails() -> None:
    assert "status" in failed(verify_task({"case": "moderate"}, optimal("bad-limits") | {"case": "moderate"}, pinned("moderate")))


def test_a_report_for_another_case_fails() -> None:
    assert "case" in failed(verify_task({"case": "moderate"}, optimal("aggressive"), pinned("moderate")))


@pytest.mark.parametrize(
    "bad",
    [
        {"weights": {"AAA": "0.2"}},  # a string weight
        {"weights": [0.2]},  # not an object
        {"status": "done"},
        {"cash": "0.1"},
    ],
)
def test_malformed_outputs_cannot_even_be_built(bad: dict) -> None:
    with pytest.raises(Exception):  # noqa: B017 - the sandbox refuses a value of the wrong type
        build_output(optimal("moderate") | bad, AllocationOutput)


def test_a_missing_cash_field_cannot_be_built() -> None:
    out = optimal("moderate")
    del out["cash"]
    with pytest.raises(Exception):  # noqa: B017
        build_output(out, AllocationOutput)


def test_tool_checks() -> None:
    given = AllocateInput(case=Case.MODERATE)
    assert verifier.verify_input("get_universe", given)["valid"] is True
    assert verifier.verify_output("get_universe", given, get_universe(given, None), "ws")["valid"] is True
    other = get_universe(AllocateInput(case=Case.AGGRESSIVE), None)
    assert verifier.verify_output("get_universe", given, other, "ws")["valid"] is False
    assert verifier.verify_output("pin_optimum", given, pinned("moderate"), "ws")["valid"] is True
    assert verifier.verify_output("pin_optimum", given, pinned("aggressive"), "ws")["valid"] is False
    assert set(TOOLS) == set(verifier.tools.INPUT_CHECKS) == set(verifier.tools.OUTPUT_CHECKS) == {Tool.GET_UNIVERSE, Tool.PIN_OPTIMUM}
