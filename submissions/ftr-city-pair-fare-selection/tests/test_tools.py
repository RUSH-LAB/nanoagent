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
from contract import CityPairInput, CityPairOutput, LookupStatus, ScenarioInput
from plugin import get_trip_request, lookup_city_pair
from plugin.fixtures import scenario as load_scenario
from plugin.fixtures import world
from plugin.rules import lookup_codes

MAX_OUTPUT_CHARS = 4000  # about 1k tokens: every tool output stays far from the hosted 65,536-token budget


def trip(scenario):
    return get_trip_request(build_output({"scenario": scenario}, ScenarioInput))


def look(first, second):
    return lookup_city_pair(build_output({"origin": first, "destination": second}, CityPairInput))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_tool_outputs_match_the_fixtures_and_stay_small(scenario: str) -> None:
    given = build_output({"scenario": scenario}, ScenarioInput)
    request = trip(scenario)
    assert verifier.verify_output("get_trip_request", given, request, ".")["valid"] is True
    assert len(json.dumps(plain_output(request))) <= MAX_OUTPUT_CHARS
    first, second = lookup_codes(world(), load_scenario(scenario))
    query = build_output({"origin": first, "destination": second}, CityPairInput)
    found = lookup_city_pair(query)
    assert found.status is LookupStatus.CONTRACT_PAIR
    assert verifier.verify_output("lookup_city_pair", query, found, ".")["valid"] is True
    assert len(json.dumps(plain_output(found))) <= MAX_OUTPUT_CHARS


def test_the_lookup_is_a_typed_record_or_a_typed_not_found() -> None:
    hit, miss = look("ATL", "CTA"), look("BOS", "DEN")
    assert isinstance(hit, CityPairOutput) and isinstance(miss, CityPairOutput)
    assert hit.status is LookupStatus.CONTRACT_PAIR and [award.airline for award in hit.awards] == ["UA", "DL"]
    assert miss.status is LookupStatus.NOT_A_CONTRACT_PAIR and miss.awards == [] and miss.route_key == "BOS-DEN"


def test_the_lookup_applies_no_policy() -> None:
    # An expired award and another airport's cheaper pair are listed like any other.
    assert [award.expiration_date for award in look("CTA", "ATL").awards] == ["2026-10-20", "2027-09-30"]
    assert look("BWI", "ATL").awards[0].ca_fare_cents == 6800


@pytest.mark.parametrize(
    ("first", "second", "match"),
    [("ORD", "ORD", "two different codes"), ("ord", "DCA", "capitals"), ("KORD", "DCA", "capitals"), ("", "DCA", "capitals")],
)
def test_the_lookup_refuses_bad_codes(first, second, match) -> None:
    with pytest.raises(ValueError, match=match):
        look(first, second)


def test_a_changed_tool_output_is_caught() -> None:
    given = build_output({"scenario": "tokyo-negotiation"}, ScenarioInput)
    request = trip("tokyo-negotiation")
    changed = build_output({**plain_output(request), "scheduled_journey_minutes": 840}, type(request))
    result = verifier.verify_output("get_trip_request", given, changed, ".")
    assert result["valid"] is False and "scheduled_journey_minutes" in result["message"]
    query = build_output({"origin": "WAS", "destination": "TYO"}, CityPairInput)
    fake = build_output({**plain_output(look("WAS", "TYO")), "status": "not_a_contract_pair"}, CityPairOutput)
    assert verifier.verify_output("lookup_city_pair", query, fake, ".")["valid"] is False


def test_the_mcp_server_serves_every_tool() -> None:
    async def session():
        server = StdioServerParameters(command=sys.executable, args=["-m", "plugin"], cwd=str(ROOT))
        async with stdio_client(server) as (read, write), ClientSession(read, write) as client:
            await client.initialize()
            names = sorted(tool.name for tool in (await client.list_tools()).tools)
            answer = await client.call_tool("lookup_city_pair", {"origin": "ORD", "destination": "DCA"})
            refused = await client.call_tool("lookup_city_pair", {"origin": "ORD", "destination": "ORD"})
            return names, answer, refused

    names, answer, refused = anyio.run(session)
    assert names == ["compute_federal_booking", "get_trip_request", "lookup_city_pair"]
    assert answer.isError is False and answer.structuredContent["route_key"] == "DCA-ORD"
    assert refused.isError is True
