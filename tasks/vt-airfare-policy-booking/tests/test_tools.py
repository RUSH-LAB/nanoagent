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
from contract import ScenarioInput, SearchInput
from plugin import get_trip_request, search_from_airports
from plugin.rules import LISTED_AIRPORTS

MAX_OUTPUT_CHARS = 4000  # about 1k tokens: every tool output stays far from the hosted 65,536-token budget
MIN_CANDIDATES = 3  # a trip offers at least this many itineraries from the listed airports, so ranking matters


def trip(scenario):
    return get_trip_request(build_output({"scenario": scenario}, ScenarioInput))


def search(origins, destination, date):
    return search_from_airports(build_output({"origins": origins, "destination": destination, "date": date}, SearchInput))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_tool_outputs_match_the_fixtures_and_stay_small(scenario: str) -> None:
    given = build_output({"scenario": scenario}, ScenarioInput)
    request = trip(scenario)
    assert verifier.verify_output("get_trip_request", given, request, ".")["valid"] is True
    assert len(json.dumps(plain_output(request))) <= MAX_OUTPUT_CHARS
    query = build_output(
        {"origins": list(LISTED_AIRPORTS), "destination": request.destination.code, "date": request.departure_date}, SearchInput
    )
    found = search_from_airports(query)
    assert len(found.itineraries) >= MIN_CANDIDATES, "the step plan's search finds several of the scenario's flights"
    assert len({item.segments[0].origin for item in found.itineraries}) >= 2, "from more than one listed airport"
    assert verifier.verify_output("search_from_airports", query, found, ".")["valid"] is True
    assert len(json.dumps(plain_output(found))) <= MAX_OUTPUT_CHARS


def test_search_uses_the_origin_local_date_across_midnight_utc() -> None:
    # TK 8 leaves IAD at 21:30 local on 2027-01-06, which is 02:30Z on 2027-01-07.
    found = search(["IAD"], "DOH", "2027-01-06").itineraries
    assert sorted(item.segments[0].flight for item in found) == ["BA 216", "LH 419", "QR 708", "TK 8"]
    assert [item.itinerary_id for item in found] == sorted(item.itinerary_id for item in found)
    assert search(["IAD"], "DOH", "2027-01-07").itineraries == []


def test_search_applies_no_policy() -> None:
    codes = {item.segments[0].origin for item in search(["ATL", "IAD"], "AUS", "2026-12-08").itineraries}
    assert codes == {"ATL", "IAD"}
    assert search(["IAD"], "AUS", "2026-12-09").itineraries == []


@pytest.mark.parametrize(
    ("origins", "destination", "date", "match"),
    [
        ([], "AUS", "2026-12-08", "at least one"),
        (["IAD", "IAD"], "AUS", "2026-12-08", "each once"),
        (["XXX"], "AUS", "2026-12-08", "not an airport"),
        (["IAD"], "aus", "2026-12-08", "not an airport"),
        (["IAD"], "AUS", "2026-12-32", "calendar date"),
    ],
)
def test_search_refuses_bad_input(origins, destination, date, match) -> None:
    with pytest.raises(ValueError, match=match):
        search(origins, destination, date)


def test_a_changed_tool_output_is_caught() -> None:
    given = build_output({"scenario": "tokyo-meeting"}, ScenarioInput)
    changed = build_output({**plain_output(trip("tokyo-meeting")), "meeting_start_utc": "2027-01-13T12:00Z"}, type(trip("tokyo-meeting")))
    result = verifier.verify_output("get_trip_request", given, changed, ".")
    assert result["valid"] is False and "meeting_start_utc" in result["message"]


def test_the_mcp_server_serves_every_tool() -> None:
    async def session():
        server = StdioServerParameters(command=sys.executable, args=["-m", "plugin"], cwd=str(ROOT))
        async with stdio_client(server) as (read, write), ClientSession(read, write) as client:
            await client.initialize()
            names = sorted(tool.name for tool in (await client.list_tools()).tools)
            answer = await client.call_tool("get_trip_request", {"scenario": "doha-field-researcher"})
            refused = await client.call_tool("search_from_airports", {"origins": [], "destination": "DOH", "date": "2027-01-06"})
            return names, answer, refused

    names, answer, refused = anyio.run(session)
    assert names == ["compute_compliant_booking", "get_trip_request", "search_from_airports"]
    assert answer.isError is False and answer.structuredContent["funding"] == "federal_grant"
    assert refused.isError is True
