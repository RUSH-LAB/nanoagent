"""Every scenario end to end without an LLM: the oracle equals the hand-written expectation, and a scripted
agent written from the handbook alone reaches it through the tools within the step budget; each broken
variant of its answer fails with the case's reason code."""

import pytest
from helpers import ROOT, SCENARIOS, broken_output, case, report, verdict
from scripted_agent import run
from slimconfig import build_output, plain_output

from contract import TOOLS, Tool, UcAuditOutput
from plugin import get_expense_report
from plugin.rules import oracle

IMPLEMENTATIONS = {Tool.GET_EXPENSE_REPORT: get_expense_report}
MAX_TOOL_CALLS = 4  # plus submit, within the hosted 6 steps whose last may not call tools


def call(tool, arguments):
    """A tool call as NanoAgent makes it: plain JSON in, built into the input class, plain JSON out."""
    given, made = TOOLS[Tool(tool)]
    output = IMPLEMENTATIONS[Tool(tool)](build_output(arguments, given))
    assert isinstance(output, made)
    return plain_output(output)


def test_every_scenario_has_a_case() -> None:
    assert sorted(SCENARIOS) == sorted(path.stem for path in (ROOT / "tests" / "cases").glob("*.json"))
    assert 6 <= len(SCENARIOS) <= 12


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_oracle_equals_the_hand_written_expectation(scenario: str) -> None:
    assert oracle(report(scenario)) == case(scenario)["expected"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_scripted_agent_reaches_the_gold_answer_within_budget(scenario: str) -> None:
    calls, submission = run(scenario, call)
    assert len(calls) <= MAX_TOOL_CALLS
    assert [tool for tool, _ in calls] == ["get_expense_report"]
    built = build_output(submission, UcAuditOutput)  # the submit tool's own shape check
    assert plain_output(built) == case(scenario)["expected"]
    result = verdict(scenario, plain_output(built))
    assert result["valid"] is True and result["score"] == 1.0, result["message"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_broken_variants_of_the_scripted_answer_fail_with_their_reason(scenario: str) -> None:
    _, submission = run(scenario, call)
    for broken in case(scenario)["broken"]:
        result = verdict(scenario, broken_output(submission, broken["edit"]))
        assert result["valid"] is False and result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])
