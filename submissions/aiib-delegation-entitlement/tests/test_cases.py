"""Every scenario end to end without an LLM: the oracle equals the hand-written expectation, and a scripted
agent written from the handbook alone reaches it through the tools within the step budget; each broken
variant of its answer fails with the case's reason code."""

import pytest
from helpers import ROOT, SCENARIOS, broken_output, case, verdict
from scripted_agent import run
from slimconfig import build_output, plain_output

from contract import TOOLS, DelegationOutput, Tool
from plugin import get_itineraries, get_trip_request
from plugin.fixtures import scenario as load_scenario
from plugin.fixtures import world
from plugin.rules import oracle

IMPLEMENTATIONS = {Tool.GET_TRIP_REQUEST: get_trip_request, Tool.GET_ITINERARIES: get_itineraries}
MAX_TOOL_CALLS = 4  # plus submit, within the hosted 6 steps whose last may not call tools


def call(tool, arguments):
    """A tool call as NanoAgent makes it: plain JSON in, built into the input class, plain JSON out."""
    given, made = TOOLS[Tool(tool)]
    output = IMPLEMENTATIONS[Tool(tool)](build_output(arguments, given))
    assert isinstance(output, made)
    return plain_output(output)


def test_every_scenario_has_a_case() -> None:
    assert sorted(SCENARIOS) == sorted(path.stem for path in (ROOT / "tests" / "cases").glob("*.json"))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_oracle_equals_the_hand_written_expectation(scenario: str) -> None:
    assert oracle(world(), load_scenario(scenario)) == case(scenario)["expected"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_scripted_agent_reaches_the_gold_answer_within_budget(scenario: str) -> None:
    calls, submission = run(scenario, call)
    assert len(calls) <= MAX_TOOL_CALLS
    assert [tool for tool, _ in calls] == ["get_trip_request", "get_itineraries"]
    built = build_output(submission, DelegationOutput)  # the submit tool's own shape check
    result = verdict(scenario, plain_output(built))
    assert result["valid"] is True and result["score"] == 1.0, result["message"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_broken_variants_of_the_scripted_answer_fail_with_their_reason(scenario: str) -> None:
    _, submission = run(scenario, call)
    for broken in case(scenario)["broken"]:
        result = verdict(scenario, broken_output(submission, broken["edit"]))
        assert result["valid"] is False and result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])
