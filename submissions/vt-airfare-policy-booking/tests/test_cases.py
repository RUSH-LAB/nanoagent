"""Every scenario end to end without an LLM: the oracle equals the hand-written expectation, the answer
is unique, and a scripted agent written from the handbook alone reaches it through the tools within the
step budget; each broken variant of its answer fails with the case's reason code."""

import pytest
from helpers import ROOT, SCENARIOS, case, verdict
from scripted_agent import run
from slimconfig import build_output, plain_output

from contract import TOOLS, Tool, VtBookingOutput
from plugin import get_trip_request, search_from_airports
from plugin.fixtures import scenario as load_scenario
from plugin.fixtures import world
from plugin.rules import needs_exception, oracle, ranking

IMPLEMENTATIONS = {Tool.GET_TRIP_REQUEST: get_trip_request, Tool.SEARCH_FROM_AIRPORTS: search_from_airports}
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
def test_the_answer_is_unique(scenario: str) -> None:
    facts = load_scenario(scenario)
    if needs_exception(facts):
        return  # nothing is ranked: the answer is the fixed needs_exception booking
    first, second = ranking(world(), facts)[:2]
    key = ("cabin", "fare_cents", "arrive_minutes")
    # The winner beats the runner-up before the last tie-break (itinerary_id) is ever needed.
    assert [first[name] for name in key] != [second[name] for name in key]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_scripted_agent_reaches_the_gold_answer_within_budget(scenario: str) -> None:
    calls, submission = run(scenario, call)
    assert len(calls) <= MAX_TOOL_CALLS
    assert calls[0][0] == "get_trip_request"
    built = build_output(submission, VtBookingOutput)  # the submit tool's own shape check
    result = verdict(scenario, plain_output(built))
    assert result["valid"] is True, result["message"]
    assert sorted(submission["required_documents"]) == sorted(case(scenario)["expected"]["required_documents"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_broken_variants_of_the_scripted_answer_fail_with_their_reason(scenario: str) -> None:
    _, submission = run(scenario, call)
    for broken in case(scenario)["broken"]:
        result = verdict(scenario, {**submission, **broken["change"]})
        assert result["valid"] is False and result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_request_text_is_flavour_only(scenario: str) -> None:
    """The structured fields alone decide the answer (C13): the oracle ignores request_text, and the scripted
    agent reaches the same submission when the words are blanked out."""
    facts = load_scenario(scenario)
    assert oracle(world(), {**facts, "request_text": ""}) == oracle(world(), facts)

    def muted(tool, arguments):
        output = call(tool, arguments)
        return {**output, "request_text": ""} if tool == "get_trip_request" else output

    assert run(scenario, muted)[1] == run(scenario, call)[1]
