"""The environment: the vendored copies stay identical, the handbook is the task's instructions, the
scenario generator reproduces the committed files, and the fixtures hold their invariants (recomputed
here with zoneinfo, which the plugin itself never uses at evaluation time)."""

import json
from datetime import datetime
from itertools import pairwise
from zoneinfo import ZoneInfo

import pytest
from helpers import DATA, ROOT, SCENARIOS

from plugin.fixtures import scenario as load_scenario
from plugin.fixtures import world
from plugin.tools_dev.scenarios import TIMEZONES, build
from plugin.world import schema_problems, stamp_minutes

SCENARIO_KEYS = [
    "scenario",
    "request_text",
    "traveler",
    "origin",
    "destination",
    "travel_date",
    "requested_cabin",
    "segments",
    "scheduled_journey_minutes",
    "ca_seats_available",
    "public_fare_offer",
    "per_diem",
]
CSV_HEADER = (
    "ITEM_NUM,AWARD_YEAR,ORIGIN_AIRPORT_ABBREV,DESTINATION_AIRPORT_ABBREV,ORIGIN_CITY_NAME,ORIGIN_STATE,ORIGIN_COUNTRY,"
    "DESTINATION_CITY_NAME,DESTINATION_STATE,DESTINATION_COUNTRY,AIRLINE_ABBREV,AWARDED_SERV,PAX_COUNT,YCA_FARE,_CA_FARE,"
    "BUSINESS_FARE,_CP_FARE,_CN_FARE,ORIGIN_AIRPORT_LOCATION,DESTINATION_AIRPORT_LOCATION,ORIGIN_CITY_STATE_AIRPORT,"
    "DESTINATION_CITY_STATE_AIRPORT,EFFECTIVE_DATE,EXPIRATION_DATE"
)


@pytest.mark.parametrize("module", ["rules.py", "world.py"])
def test_the_verifier_runs_the_same_code(module: str) -> None:
    assert (ROOT / "verifier" / module).read_bytes() == (ROOT / "src" / "plugin" / module).read_bytes()


def instructions(manifest_text):
    """The book-federal-fare task's instructions: the `|-` block scalar under it, unindented."""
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


def test_the_handbook_pins_its_sources_and_states_the_toy_rules() -> None:
    handbook = (DATA / "handbook.md").read_text(encoding="utf-8")
    snapshot = json.loads((DATA / "city_pairs.json").read_text(encoding="utf-8"))
    assert snapshot["source"]["sha256"] in handbook and snapshot["source"]["url"] in handbook
    assert "https://www.ecfr.gov/current/title-41/subtitle-F/chapter-301/subchapter-B/part-301-10" in handbook
    assert "https://www.ecfr.gov/current/title-41/subtitle-F/chapter-301/subchapter-B/part-301-11" in handbook
    for heading in ("## Clarifications (toy rules)", "## Rules not in scope", "## Step plan"):
        assert heading in handbook
    for section in ("301-10.100", "301-10.110", "301-10.111", "301-11.20", "FTR Case 2025-05"):
        assert section in handbook
    assert "personal travel" in handbook.split("## Rules not in scope")[1]
    assert [f"**C{n} " in handbook for n in range(1, 11)] == [True] * 10


def test_the_snapshot_keeps_gsas_columns_and_values_verbatim() -> None:
    snapshot = json.loads((DATA / "city_pairs.json").read_text(encoding="utf-8"))
    assert ",".join(snapshot["columns"]) == CSV_HEADER
    assert snapshot["source"]["rows_in_source"] == 17403
    assert all(list(row) == snapshot["columns"] and all(isinstance(value, str) for value in row.values()) for row in snapshot["rows"])
    assert all(row["AWARD_YEAR"] == "2027" and row["_CN_FARE"] == "0" for row in snapshot["rows"])
    assert sorted(snapshot["why"]) == sorted({f"{row['ORIGIN_AIRPORT_ABBREV']}-{row['DESTINATION_AIRPORT_ABBREV']}" for row in snapshot["rows"]})
    # Real values spot-checked against the downloaded CSV (TIER2_DESIGNS.md, T6 data snapshot).
    by_item = {(row["ITEM_NUM"], row["AIRLINE_ABBREV"]): row for row in snapshot["rows"]}
    assert [by_item[("4197", "UA")][column] for column in ("YCA_FARE", "_CA_FARE", "BUSINESS_FARE", "_CP_FARE")] == ["1365", "1127", "4739", "0"]
    assert by_item[("17325", "DL")]["EFFECTIVE_DATE"] == "10/22/2026" and by_item[("17325", "UA")]["EXPIRATION_DATE"] == "10/20/2026"


def test_the_fixtures_hold_their_schema() -> None:
    assert schema_problems(world()) == []


def test_the_generator_reproduces_the_committed_scenarios() -> None:
    for name, text in build().items():
        assert (DATA / "scenarios" / name).read_text(encoding="utf-8") == text, name


def utc(code, local):
    return datetime.strptime(local, "%Y-%m-%dT%H:%M").replace(tzinfo=ZoneInfo(TIMEZONES[code]))


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_each_scenario_is_consistent(scenario: str) -> None:
    facts = load_scenario(scenario)
    assert list(facts) == SCENARIO_KEYS and facts["scenario"] == scenario
    segments = facts["segments"]
    assert segments[0]["origin"] == facts["origin"] and segments[-1]["destination"] == facts["destination"]
    assert segments[0]["depart_local"][:10] == facts["travel_date"]
    for segment, following in pairwise(segments):
        assert segment["destination"] == following["origin"]
        assert stamp_minutes(following["depart_utc"]) > stamp_minutes(segment["arrive_utc"])
    for segment in segments:
        leaves, lands = utc(segment["origin"], segment["depart_local"]), utc(segment["destination"], segment["arrive_local"])
        assert segment["in_air_minutes"] == (lands - leaves).total_seconds() // 60 > 0
        assert stamp_minutes(segment["arrive_utc"]) - stamp_minutes(segment["depart_utc"]) == segment["in_air_minutes"]
    scheduled = stamp_minutes(segments[-1]["arrive_utc"]) - stamp_minutes(segments[0]["depart_utc"])
    assert facts["scheduled_journey_minutes"] == scheduled >= sum(segment["in_air_minutes"] for segment in segments)
    per_diem = facts["per_diem"]
    start, end = per_diem["travel_status_start_local"], per_diem["travel_status_end_local"]
    assert per_diem["travel_status_minutes"] == (utc(facts["origin"], end) - utc(facts["origin"], start)).total_seconds() // 60
    assert per_diem["calendar_days"] == (stamp_minutes(end[:10] + "T00:00") - stamp_minutes(start[:10] + "T00:00")) // 1440 + 1
    location = world()["per_diem"][per_diem["location_id"]]
    assert location["oconus"] is (not world()["airports"][facts["destination"]]["conus"])
    assert facts["traveler"]["employer_type"] in ("federal_civilian", "contractor", "dc_government", "dc_courts")
    assert "2026-10-01" <= facts["travel_date"] <= "2027-09-30"  # FY2027, the snapshot's year
