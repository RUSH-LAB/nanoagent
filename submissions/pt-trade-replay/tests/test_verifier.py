import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, Case, ReplayInput, ReplayOutput, Task, Tool
from plugin.tools import get_trades, pin_replay


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(arguments: dict, output: dict, reference) -> dict:
    given, made = TASKS[Task.REPLAY_TRADES]
    return verifier.verify_task("replay-trades", build_output(arguments, given), build_output(output, made), reference, "ws")


def pinned(case: str):
    return pin_replay(ReplayInput(case=Case(case)), None)


def perfect(case: str) -> dict:
    return plain_output(pinned(case).expected)


def failed(verdict: dict) -> set:
    return {c["name"] for c in verdict["details"]["checks"] if not c["ok"]}


@pytest.mark.parametrize("case", ["main", "all-rejected", "same-day", "bad-rows", "duplicate-ids"])
def test_the_answer_key_passes_in_every_case(case: str) -> None:
    verdict = verify_task({"case": case}, perfect(case), pinned(case))
    assert verdict["valid"] is True and verdict["score"] == 1.0


def test_rounded_answers_pass() -> None:
    out = perfect("main")
    out |= {"cash": 14942.0, "realized_pnl": 2250.0, "total_fees": 8.0, "turnover": 1.7775, "hhi": 0.5284, "cash_exposure": 0.6473}
    assert verify_task({"case": "main"}, out, pinned("main"))["valid"] is True


def test_lifo_instead_of_fifo_names_realized_pnl() -> None:
    out = perfect("main") | {"realized_pnl": 1750.0}
    assert failed(verify_task({"case": "main"}, out, pinned("main"))) == {"realized-pnl"}


def test_ignoring_the_date_order_changes_the_positions() -> None:
    out = perfect("main") | {"positions": {"AAA": 20, "DDD": 10}}
    assert "positions" in failed(verify_task({"case": "main"}, out, pinned("main")))


def test_executing_the_oversell_or_the_overspend_fails() -> None:
    assert failed(verify_task({"case": "main"}, perfect("main") | {"rejected_trade_ids": ["t5"]}, pinned("main"))) == {"rejected-trade-ids"}
    assert failed(verify_task({"case": "main"}, perfect("main") | {"rejected_trade_ids": []}, pinned("main"))) == {"rejected-trade-ids"}


def test_rejected_ids_order_does_not_matter_but_duplicates_fail() -> None:
    assert verify_task({"case": "main"}, perfect("main") | {"rejected_trade_ids": ["t6", "t5"]}, pinned("main"))["valid"] is True
    assert not verify_task({"case": "main"}, perfect("main") | {"rejected_trade_ids": ["t5", "t5", "t6"]}, pinned("main"))["valid"]


def test_fees_forgotten_in_cash() -> None:
    out = perfect("main")
    assert failed(verify_task({"case": "main"}, out | {"cash": out["cash"] + 8.0}, pinned("main"))) == {"cash"}


def test_turnover_that_counts_rejected_trades_fails() -> None:
    out = perfect("main") | {"turnover": (35550.0 + 60 * 110) / 20000.0}
    assert failed(verify_task({"case": "main"}, out, pinned("main"))) == {"turnover"}


def test_a_closed_position_must_not_be_listed() -> None:
    out = perfect("main") | {"positions": {"AAA": 70, "DDD": 10, "BBB": 0}}
    assert "positions" in failed(verify_task({"case": "main"}, out, pinned("main")))


def test_tolerance_boundary() -> None:
    out = perfect("main")
    assert verify_task({"case": "main"}, out | {"cash": out["cash"] + 0.004}, pinned("main"))["valid"] is True
    assert verify_task({"case": "main"}, out | {"cash": out["cash"] + 0.02}, pinned("main"))["valid"] is False


def test_null_hhi_when_no_positions() -> None:
    out = perfect("all-rejected")
    assert out["hhi"] is None and out["positions"] == {}
    assert failed(verify_task({"case": "all-rejected"}, out | {"hhi": 0.0}, pinned("all-rejected"))) == {"hhi"}


def test_malformed_rows_still_give_a_report() -> None:
    out = perfect("bad-rows")
    assert out["status"] == "ok" and out["rejected_trade_ids"] == ["t10", "t11", "t5", "t6"]
    wrong = out | {"rejected_trade_ids": ["t5", "t6"]}
    assert failed(verify_task({"case": "bad-rows"}, wrong, pinned("bad-rows"))) == {"rejected-trade-ids"}


def test_an_invalid_log_must_be_refused_not_replayed() -> None:
    replayed = perfect("main") | {"case": "duplicate-ids"}
    verdict = verify_task({"case": "duplicate-ids"}, replayed, pinned("duplicate-ids"))
    assert verdict["valid"] is False and "status" in failed(verdict)


def test_a_valid_log_reported_invalid_fails() -> None:
    out = perfect("duplicate-ids") | {"case": "main"}
    assert "status" in failed(verify_task({"case": "main"}, out, pinned("main")))


def test_a_report_for_another_case_fails() -> None:
    assert "case" in failed(verify_task({"case": "main"}, perfect("same-day"), pinned("main")))


@pytest.mark.parametrize(
    "bad",
    [
        {"cash": "14942.00"},  # a string
        {"positions": {"AAA": 70.5}},  # a fractional share count
        {"status": "done"},
        {"rejected_trade_ids": "t5"},  # not a list
    ],
)
def test_malformed_outputs_cannot_even_be_built(bad: dict) -> None:
    with pytest.raises(Exception):  # noqa: B017 - the sandbox refuses a value of the wrong type
        build_output(perfect("main") | bad, ReplayOutput)


def test_a_missing_field_cannot_be_built() -> None:
    out = perfect("main")
    del out["hhi"]
    with pytest.raises(Exception):  # noqa: B017
        build_output(out, ReplayOutput)


def test_tool_checks() -> None:
    given = ReplayInput(case=Case.MAIN)
    assert verifier.verify_input("get_trades", given)["valid"] is True
    assert verifier.verify_output("get_trades", given, get_trades(given, None), "ws")["valid"] is True
    other = get_trades(ReplayInput(case=Case.SAME_DAY), None)
    assert verifier.verify_output("get_trades", given, other, "ws")["valid"] is False
    assert verifier.verify_output("pin_replay", given, pinned("main"), "ws")["valid"] is True
    assert verifier.verify_output("pin_replay", given, pinned("same-day"), "ws")["valid"] is False
    assert set(TOOLS) == set(verifier.tools.INPUT_CHECKS) == set(verifier.tools.OUTPUT_CHECKS) == {Tool.GET_TRADES, Tool.PIN_REPLAY}
