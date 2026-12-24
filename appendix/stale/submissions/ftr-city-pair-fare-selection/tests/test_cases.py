"""Every scenario end to end without an LLM: the oracle equals the hand-written expectation, the answer
is unique, and a scripted agent written from the handbook alone reaches it through the tools within the
step budget; each broken variant of its answer fails with the case's reason code."""

import pytest
from helpers import ROOT, SCENARIOS, case, verdict
from scripted_agent import run
from slimconfig import build_output, plain_output

from contract import TOOLS, FtrBookingOutput, Tool
from plugin import get_trip_request, lookup_city_pair
from plugin.fixtures import scenario as load_scenario
from plugin.fixtures import world
from plugin.rules import in_effect, is_eligible, lookup_codes, oracle
from plugin.world import awards

IMPLEMENTATIONS = {Tool.GET_TRIP_REQUEST: get_trip_request, Tool.LOOKUP_CITY_PAIR: lookup_city_pair}
MAX_TOOL_CALLS = 4  # plus submit, within the hosted 6 steps whose last may not call tools


def call(tool, arguments):
    """A tool call as NanoAgent makes it: plain JSON in, built into the input class, plain JSON out."""
    given, made = TOOLS[Tool(tool)]
    output = IMPLEMENTATIONS[Tool(tool)](build_output(arguments, given))
    assert isinstance(output, made)
    return plain_output(output)


def test_every_scenario_has_a_case() -> None:
    assert sorted(SCENARIOS) == sorted(path.stem for path in (ROOT / "tests" / "cases").glob("*.json"))
    assert sorted(SCENARIOS) == sorted(path.stem for path in (ROOT / "src" / "plugin" / "data" / "scenarios").glob("*.json"))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_oracle_equals_the_hand_written_expectation(scenario: str) -> None:
    assert oracle(world(), load_scenario(scenario)) == case(scenario)["expected"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_answer_is_unique(scenario: str) -> None:
    """Exactly one award of the trip's route is in effect on the travel date, so the fare is never a choice
    between two rows; the rest of the answer is a function of that award and the typed facts."""
    facts = load_scenario(scenario)
    if not is_eligible(facts):
        return  # nothing is priced: the answer is the fixed not_eligible one
    found = awards(world(), *lookup_codes(world(), facts))
    assert found, "every trip has a contract pair under the right codes"
    assert len([award for award in found if in_effect(award, facts["travel_date"])]) == 1


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_scripted_agent_reaches_the_gold_answer_within_budget(scenario: str) -> None:
    calls, submission = run(scenario, call)
    assert len(calls) <= MAX_TOOL_CALLS
    assert calls[0][0] == "get_trip_request"
    built = build_output(submission, FtrBookingOutput)  # the submit tool's own shape check
    result = verdict(scenario, plain_output(built))
    assert result["valid"] is True, result["message"]
    assert submission == case(scenario)["expected"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_broken_variants_of_the_scripted_answer_fail_with_their_reason(scenario: str) -> None:
    _, submission = run(scenario, call)
    for broken in case(scenario)["broken"]:
        result = verdict(scenario, {**submission, **broken["change"]})
        assert result["valid"] is False and result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_request_text_is_flavour_only(scenario: str) -> None:
    """The structured fields alone decide the answer (C1): the oracle ignores request_text, and the scripted
    agent reaches the same submission when the words are blanked out."""
    facts = load_scenario(scenario)
    assert oracle(world(), {**facts, "request_text": ""}) == oracle(world(), facts)

    def muted(tool, arguments):
        output = call(tool, arguments)
        return {**output, "request_text": ""} if tool == "get_trip_request" else output

    assert run(scenario, muted)[1] == run(scenario, call)[1]
