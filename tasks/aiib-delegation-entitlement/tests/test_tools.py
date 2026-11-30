"""The tools: what they return, what they refuse, how big their outputs are, and the real MCP server."""

import json
import sys

import anyio
import pytest
from helpers import ROOT, SCENARIOS
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from slimconfig import build_output, plain_output

import verifier
from contract import ItinerariesInput, ScenarioInput
from plugin import get_itineraries, get_trip_request

MAX_OUTPUT_CHARS = 5500  # under about 1.5k tokens: every tool output stays far from the hosted 65,536-token budget


def trip(scenario):
    return get_trip_request(build_output({"scenario": scenario}, ScenarioInput))


def lookup(ids):
    return get_itineraries(build_output({"itinerary_ids": ids}, ItinerariesInput))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_tool_outputs_match_the_fixtures_and_stay_small(scenario: str) -> None:
    given = build_output({"scenario": scenario}, ScenarioInput)
    request = trip(scenario)
    assert verifier.verify_output("get_trip_request", given, request, ".")["valid"] is True
    assert len(json.dumps(plain_output(request))) <= MAX_OUTPUT_CHARS
    assert 3 <= len(request.travelers) <= 5
    ids = list(dict.fromkeys(member.itinerary_id for member in request.travelers))
    query = build_output({"itinerary_ids": ids}, ItinerariesInput)
    found = get_itineraries(query)
    assert [item.itinerary_id for item in found.itineraries] == ids
    assert verifier.verify_output("get_itineraries", query, found, ".")["valid"] is True
    assert len(json.dumps(plain_output(found))) <= MAX_OUTPUT_CHARS


def test_itineraries_come_back_in_the_order_asked() -> None:
    assert [item.itinerary_id for item in lookup(["I923", "I730"]).itineraries] == ["I923", "I730"]


def test_itineraries_show_the_three_cabins_fares_and_no_premium_economy() -> None:
    found = {item.itinerary_id: item for item in lookup(["I730", "I207"]).itineraries}
    assert (found["I730"].economy_fare_cents, found["I730"].business_fare_cents, found["I730"].first_fare_cents) == (41200, 128800, None)
    assert found["I207"].first_fare_cents == 498000
    assert "premium" not in json.dumps(plain_output(found["I730"]))


@pytest.mark.parametrize(
    ("ids", "match"),
    [([], "at least one"), (["I730", "I730"], "each once"), (["I000"], "not an itinerary"), (["i730"], "not an itinerary")],
)
def test_get_itineraries_refuses_bad_input(ids, match) -> None:
    with pytest.raises(ValueError, match=match):
        lookup(ids)


def test_a_changed_tool_output_is_caught() -> None:
    given = build_output({"scenario": "hanoi-grid-mission"}, ScenarioInput)
    request = plain_output(trip("hanoi-grid-mission"))
    request["planning_unit"] = "STR"
    changed = build_output(request, type(trip("hanoi-grid-mission")))
    result = verifier.verify_output("get_trip_request", given, changed, ".")
    assert result["valid"] is False and "planning_unit" in result["message"]


def test_the_mcp_server_serves_every_tool() -> None:
    async def session():
        server = StdioServerParameters(command=sys.executable, args=["-m", "plugin"], cwd=str(ROOT))
        async with stdio_client(server) as (read, write), ClientSession(read, write) as client:
            await client.initialize()
            names = sorted(tool.name for tool in (await client.list_tools()).tools)
            answer = await client.call_tool("get_trip_request", {"scenario": "seoul-cofinancing-roundtable"})
            refused = await client.call_tool("get_itineraries", {"itinerary_ids": []})
            return names, answer, refused

    names, answer, refused = anyio.run(session)
    assert names == ["compute_delegation_entitlements", "get_itineraries", "get_trip_request"]
    assert answer.isError is False and answer.structuredContent["planning_unit"] == "RSK"
    assert refused.isError is True
