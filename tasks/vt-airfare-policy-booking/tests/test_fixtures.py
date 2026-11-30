"""The environment: the vendored copies stay identical, the handbook is the task's instructions, the
generator reproduces the committed fixtures, and the fixtures hold their invariants (recomputed here with
zoneinfo, which the plugin itself never uses at evaluation time)."""

import json
from datetime import datetime
from itertools import pairwise
from zoneinfo import ZoneInfo

import pytest
from helpers import DATA, ROOT, SCENARIOS

from contract import BasePoint
from plugin.fixtures import world
from plugin.tools_dev.generate import build
from plugin.world import schema_problems

SCENARIO_KEYS = [
    "scenario",
    "request_text",
    "booking_date",
    "traveler_id",
    "destination",
    "departure_date",
    "meeting_start_local",
    "meeting_start_utc",
    "requested_cabin",
    "funding",
    "personal_days",
    "business_only_fare_cents",
    "checked_bags",
    "requested_extras",
]


@pytest.mark.parametrize("module", ["rules.py", "world.py"])
def test_the_verifier_runs_the_same_code(module: str) -> None:
    assert (ROOT / "verifier" / module).read_bytes() == (ROOT / "src" / "plugin" / module).read_bytes()


def instructions(manifest_text):
    """The book-vt-trip task's instructions: the `|-` block scalar under it, unindented."""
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
        "https://controller.vt.edu/travel/20335e.html",
        "Last Revised 10/02/2025",
        "2026-11-02",
        "## Clarifications (toy rules)",
        "## Rules not in scope",
        '"include but are not limited to"',
        "## Step plan",
    ):
        assert needle in handbook


def test_the_generator_reproduces_the_committed_fixtures() -> None:
    files = build()
    assert sorted(files) == sorted(
        path.relative_to(DATA).as_posix() for path in DATA.rglob("*.json")
    )
    for relative, text in files.items():
        assert (DATA / relative).read_text(encoding="utf-8") == text, relative


def test_the_fixtures_follow_the_schema() -> None:
    assert schema_problems(world()) == []


def local(stamp, timezone):
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%M").replace(tzinfo=ZoneInfo(timezone))


def utc(stamp):
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=ZoneInfo("UTC"))


def test_segment_times_are_consistent() -> None:
    airports = world()["airports"]
    for segment in world()["segments"].values():
        depart = local(segment["depart_local"], airports[segment["origin"]]["timezone"])
        arrive = local(segment["arrive_local"], airports[segment["destination"]]["timezone"])
        assert depart == utc(segment["depart_utc"]) and arrive == utc(segment["arrive_utc"]), segment["segment_id"]
        assert (arrive - depart).total_seconds() == segment["in_air_minutes"] * 60


def test_itinerary_totals_and_fares() -> None:
    data = world()
    for record in data["itineraries"].values():
        segments = [data["segments"][segment_id] for segment_id in record["segment_ids"]]
        layovers = [int((utc(b["depart_utc"]) - utc(a["arrive_utc"])).total_seconds() // 60) for a, b in pairwise(segments)]
        assert record["layover_minutes"] == layovers and record["connections"] == len(segments) - 1
        assert record["total_in_air_minutes"] == sum(segment["in_air_minutes"] for segment in segments)
        assert record["longest_segment_minutes"] == max(segment["in_air_minutes"] for segment in segments)
        assert record["total_elapsed_minutes"] == int((utc(segments[-1]["arrive_utc"]) - utc(segments[0]["depart_utc"])).total_seconds() // 60)
        international = not data["airports"][segments[-1]["destination"]]["continental_us"]
        sold = [cabin for cabin, fare in record["fares_cents"].items() if fare is not None]
        assert "economy" in sold and (not international or {"premium_economy", "business"} <= set(sold)), record["itinerary_id"]
        assert all(isinstance(fare, int) and fare > 0 for fare in record["fares_cents"].values() if fare is not None)


def test_code_shares_are_declared() -> None:
    carriers = world()["carriers"]
    for segment in world()["segments"].values():
        if segment["marketing_carrier"] != segment["operating_carrier"]:
            assert segment["marketing_carrier"] in carriers[segment["operating_carrier"]]["codeshare_partners"]
        # No foreign-marketed flight on a U.S. carrier's plane: both readings of "code-share" agree on every segment.
        assert carriers[segment["marketing_carrier"]]["us_flag_carrier"] or not carriers[segment["operating_carrier"]]["us_flag_carrier"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_scenario_files_hold_facts_only(scenario: str) -> None:
    facts = json.loads((DATA / "scenarios" / f"{scenario}.json").read_text(encoding="utf-8"))
    assert list(facts) == SCENARIO_KEYS and facts["scenario"] == scenario  # no expected answer anywhere
    assert facts["traveler_id"] in world()["travelers"] and facts["destination"] in world()["airports"]
    assert (facts["personal_days"] > 0) == (facts["business_only_fare_cents"] is not None)
    assert world()["travelers"][facts["traveler_id"]]["base_point"] in {member.value for member in BasePoint}
    if facts["meeting_start_local"] is not None:
        timezone = world()["airports"][facts["destination"]]["timezone"]
        assert local(facts["meeting_start_local"], timezone) == utc(facts["meeting_start_utc"])
    else:
        assert facts["meeting_start_utc"] is None


def test_gitignore_keeps_the_bundled_data() -> None:
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").split()
    assert not any(pattern in ("*.json", "*.md", "data/", "src/") for pattern in ignored)
