"""The environment: the vendored copies stay identical, the handbook is the task's instructions, the
generator reproduces the committed fixtures, the fixtures hold their invariants (UTC times recomputed
here with zoneinfo, which the plugin never uses at evaluation time), every policy fact is a typed field,
and the scenarios together cover every trap the design asks for."""

import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from helpers import DATA, ROOT, SCENARIOS
from scripted_agent import run
from slimconfig import build_output, plain_output

from contract import TOOLS, Tool
from plugin import get_itineraries, get_trip_request
from plugin.fixtures import scenario as load_scenario
from plugin.fixtures import world
from plugin.rules import approver_basis, cumulative_in_air, oracle, org_problems
from plugin.tools_dev.generate import build
from plugin.world import schema_problems

SCENARIO_KEYS = ["scenario", "request_text", "request_date", "mission", "planning_unit", "travelers"]
MEMBER_KEYS = ["traveler_id", "trip_purpose", "requested_cabin", "itinerary_id"]
IMPLEMENTATIONS = {Tool.GET_TRIP_REQUEST: get_trip_request, Tool.GET_ITINERARIES: get_itineraries}


@pytest.mark.parametrize("module", ["rules.py", "world.py"])
def test_the_verifier_runs_the_same_code(module: str) -> None:
    assert (ROOT / "verifier" / module).read_bytes() == (ROOT / "src" / "plugin" / module).read_bytes()


def instructions(manifest_text):
    """The task's instructions: the `|-` block scalar under it, unindented."""
    lines = manifest_text.split("\n")
    start = lines.index("    instructions: |-") + 1
    block = []
    for line in lines[start:]:
        if line and not line.startswith("      "):
            break
        block.append(line[6:])
    return "\n".join(block).rstrip("\n")


def test_the_handbook_is_the_task_instructions() -> None:
    handbook = (DATA / "handbook.md").read_text(encoding="utf-8")
    assert instructions((ROOT / "nanoagent.yaml").read_text(encoding="utf-8")) == handbook.rstrip("\n")
    assert len(handbook.split()) <= 1500


def test_the_handbook_pins_its_source_and_states_the_toy_rules() -> None:
    handbook = (DATA / "handbook.md").read_text(encoding="utf-8")
    for needle in (
        "ILF-2024-005",
        "December 6, 2024",
        "fdcbc73c19d6f3ba57719fb924150f1cecc6394035a76006795046490262161f",
        "or above, as appropriate",  # s. 5.2.8 in full
        "s. 5.3.1",  # s. 3.7 names both exceptions
        "cost center",  # s. 4.1.6 names the Cost Center's Budget Holder
        "no traveler is ever their own TAA or Budget Holder approver",  # the verifier's no-self-approval check
        "## Clarifications (toy rules)",
        "## Rules not in scope",
        "the President's own travel",
        "## Step plan",
    ):
        assert needle in handbook


def test_the_generator_reproduces_the_committed_fixtures() -> None:
    files = build()
    assert sorted(files) == sorted(path.relative_to(DATA).as_posix() for path in DATA.rglob("*.json"))
    for relative, text in files.items():
        assert (DATA / relative).read_text(encoding="utf-8") == text, relative


def test_the_fixtures_follow_the_schema() -> None:
    assert schema_problems(world()) == []
    assert org_problems(world()) == []


def local(stamp, timezone):
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%M").replace(tzinfo=ZoneInfo(timezone))


def utc(stamp):
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=ZoneInfo("UTC"))


def test_segment_times_and_itinerary_totals_are_consistent() -> None:
    data = world()
    for item in data["segments"].values():
        depart = local(item["depart_local"], data["airports"][item["origin"]]["timezone"])
        arrive = local(item["arrive_local"], data["airports"][item["destination"]]["timezone"])
        assert depart == utc(item["depart_utc"]) and arrive == utc(item["arrive_utc"]), item["segment_id"]
        assert (arrive - depart).total_seconds() == item["in_air_minutes"] * 60
    for record in data["itineraries"].values():
        segments = [data["segments"][segment_id] for segment_id in record["segment_ids"]]
        assert record["total_in_air_minutes"] == sum(item["in_air_minutes"] for item in segments)
        assert record["total_elapsed_minutes"] == record["total_in_air_minutes"] + sum(record["layover_minutes"])
    origins = {data["segments"][record["segment_ids"][0]]["origin"] for record in data["itineraries"].values()}
    assert origins == {"PEK", "HKG"}  # headquarters in Beijing, and the Hong Kong office


def test_staff_fly_from_their_own_base() -> None:
    """A traveler's itinerary starts at the airport of their Scheduled Working Location (travelers.json), so a
    posted colleague's cumulative flight time differs from the Beijing party's on the same mission."""
    data = world()
    base_airport = {"Beijing": "PEK", "Hong Kong": "HKG"}
    for scenario in SCENARIOS:
        for member in load_scenario(scenario)["travelers"]:
            first = data["segments"][data["itineraries"][member["itinerary_id"]]["segment_ids"][0]]
            assert first["origin"] == base_airport[data["travelers"][member["traveler_id"]]["base_point"]], member


def test_every_requested_cabin_is_sold_on_the_travelers_itinerary() -> None:
    """C11 needs a fare for the requested and the entitled cabin; economy and business are always sold, so only
    a first-class request needs checking."""
    data = world()
    for scenario in SCENARIOS:
        for member in load_scenario(scenario)["travelers"]:
            fares = data["itineraries"][member["itinerary_id"]]["fares_cents"]
            assert fares["economy"] is not None and fares["business"] is not None
            assert fares[member["requested_cabin"]] is not None, member
            assert fares["economy"] < fares["business"] and (fares["first"] is None or fares["business"] < fares["first"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_scenario_files_hold_facts_only(scenario: str) -> None:
    facts = json.loads((DATA / "scenarios" / f"{scenario}.json").read_text(encoding="utf-8"))
    assert list(facts) == SCENARIO_KEYS and facts["scenario"] == scenario  # no expected answer anywhere
    assert facts["planning_unit"] in world()["units"]
    ids = [member["traveler_id"] for member in facts["travelers"]]
    assert 3 <= len(ids) <= 5 and len(set(ids)) == len(ids)
    for member in facts["travelers"]:
        assert list(member) == MEMBER_KEYS
        assert member["itinerary_id"] in world()["itineraries"]
        assert world()["people"][member["traveler_id"]]["senior_role"] != "president"  # out of scope


def call(tool, arguments):
    given, _ = TOOLS[Tool(tool)]
    return plain_output(IMPLEMENTATIONS[Tool(tool)](build_output(arguments, given)))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_every_policy_fact_is_a_structured_field(scenario: str) -> None:
    """The answer never depends on request_text or mission: blanking them changes nothing, and the scripted
    agent, which reads only typed fields, reaches the oracle's answer through the tools."""
    facts = load_scenario(scenario)
    assert oracle(world(), {**facts, "request_text": "", "mission": ""}) == oracle(world(), facts)

    def blanked(tool, arguments):
        output = call(tool, arguments)
        return {**output, "request_text": "", "mission": ""} if tool == "get_trip_request" else output

    _, submission = run(scenario, blanked)
    assert submission == oracle(world(), facts)


def test_the_scenarios_cover_every_trap() -> None:
    data = world()
    seen = {"minutes": set(), "roles": set(), "grades": set(), "bases": set(), "requests": set()}
    for scenario in SCENARIOS:
        facts = load_scenario(scenario)
        key = {item["traveler_id"]: item for item in oracle(data, facts)["travelers"]}
        for member in facts["travelers"]:
            person, got = data["people"][member["traveler_id"]], key[member["traveler_id"]]
            minutes = cumulative_in_air(data, member["itinerary_id"])
            legs = len(data["itineraries"][member["itinerary_id"]]["segment_ids"])
            seen["minutes"].add(minutes)
            seen["requests"].add(f"{minutes}-{'nonstop' if legs == 1 else 'connection'}" if minutes in (239, 240) else "other")
            if member["trip_purpose"] == "training" and person["senior_role"] != "none":
                seen["requests"].add("senior-training")
            if data["segments"][data["itineraries"][member["itinerary_id"]]["segment_ids"][0]]["origin"] != "PEK":
                seen["requests"].add("other-origin")
            if member["trip_purpose"] == "training" and minutes == 240:
                seen["requests"].add("training-at-threshold")
            if got["upgrade_levels"] == 2:
                seen["requests"].add("two-levels")
            seen["roles"].add(person["senior_role"])
            seen["grades"].add(person["grade"])
            seen["bases"].add(approver_basis(data, member["traveler_id"])[1])
            if member["trip_purpose"] == "training" and minutes >= 240:
                seen["requests"].add("training-long-flight")
            if member["requested_cabin"] == "first":
                seen["requests"].add("first")
            if got["upgrade_levels"] == 0 and member["requested_cabin"] != got["entitled_cabin"]:
                seen["requests"].add("below-entitlement")
            if got["upgrade_levels"] > 0 and minutes < 240 and person["senior_role"] == "none":
                seen["requests"].add("short-flight-upgrade")
            if got["budget_holder_approver_id"] is not None:
                seen["requests"].add("cross-unit")
            if len(data["itineraries"][member["itinerary_id"]]["segment_ids"]) > 1 and minutes >= 240:
                seen["requests"].add("legs-add-up")
    assert {239, 240} <= seen["minutes"]
    assert seen["roles"] == {"vice_president", "executive_committee", "ceiu_head", "none"}
    assert seen["grades"] == {"vice_president", "director_general", "director", "manager", "senior_professional", "professional", "associate"}
    assert seen["bases"] == {"vice_president", "unit_head_reporting_to_president", "direct_supervisor", "walked_up"}
    assert seen["requests"] == {
        "training-long-flight",
        "first",
        "below-entitlement",
        "short-flight-upgrade",
        "cross-unit",
        "legs-add-up",
        "senior-training",  # a Vice President enrolled as a participant keeps business (C3a before C3b)
        "other-origin",  # a traveler posted to Hong Kong, whose own flight time decides
        "training-at-threshold",  # a participant on exactly 240 minutes is still economy
        "two-levels",
        # the four-hour threshold straddled in both directions: a nonstop and a connection on each side
        "239-nonstop",
        "240-connection",
        "240-nonstop",
        "239-connection",
        "other",
    }


def test_gitignore_keeps_the_bundled_data() -> None:
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").split()
    assert not any(pattern in ("*.json", "*.md", "data/", "src/") for pattern in ignored)


def test_a_travelling_budget_holder_signs_for_colleagues_but_never_for_themselves() -> None:
    """In five delegations the planning unit's Budget Holder travels too (C8): their own entry has no
    Budget Holder approver, every colleague from another unit names them, and no one approves themselves."""
    data, seen = world(), []
    for scenario in SCENARIOS:
        facts = load_scenario(scenario)
        holder = data["units"][facts["planning_unit"]]["budget_holder_id"]
        key = {item["traveler_id"]: item for item in oracle(data, facts)["travelers"]}
        if holder in key:
            seen.append(scenario)
            assert key[holder]["budget_holder_approver_id"] is None
            for tid, item in key.items():
                cross_unit = data["people"][tid]["business_unit"] != facts["planning_unit"]
                assert item["budget_holder_approver_id"] == (holder if cross_unit else None)
                assert tid not in (item["pre_trip_approver_id"], item["budget_holder_approver_id"])
    assert sorted(seen) == [
        "london-green-bond-launch",
        "manila-safeguards-week",
        "seoul-cofinancing-roundtable",
        "tashkent-delegation",
        "ulaanbaatar-delegation",
    ]
