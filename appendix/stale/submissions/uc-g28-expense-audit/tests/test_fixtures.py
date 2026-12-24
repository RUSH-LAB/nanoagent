"""The bundled data and the shared modules: every scenario passes the schema, trip minutes agree with real
clock arithmetic in the home timezone, the verifier's rules.py and world.py are byte-identical to the
plugin's, and the handbook is the task's instructions word for word."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from helpers import DATA, ROOT, SCENARIOS, report

from plugin.world import local_minutes, schema_problems

HOME = ZoneInfo("America/Los_Angeles")  # every traveler is based at a California campus


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_every_scenario_passes_the_schema(scenario: str) -> None:
    built = report(scenario)
    assert schema_problems(built) == []
    assert built["scenario"] == scenario


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_trip_minutes_match_real_clock_arithmetic(scenario: str) -> None:
    built = report(scenario)
    left = datetime.fromisoformat(built["departure_local"]).replace(tzinfo=HOME)
    back = datetime.fromisoformat(built["return_local"]).replace(tzinfo=HOME)
    assert int((back - left).total_seconds() // 60) == built["total_trip_minutes"]
    assert left.utcoffset() == back.utcoffset()  # no DST change mid-trip, so local minutes are exact
    assert built["departure_local"] >= "2026-07-01"  # the pinned G-28 is effective 7/1/2026


def test_scenario_files_are_exactly_the_enum_members() -> None:
    assert sorted(SCENARIOS) == sorted(path.stem for path in (DATA / "scenarios").glob("*.json"))


@pytest.mark.parametrize("name", ["rules.py", "world.py"])
def test_shared_modules_are_byte_identical(name: str) -> None:
    assert (ROOT / "verifier" / name).read_bytes() == (ROOT / "src" / "plugin" / name).read_bytes()


def test_the_handbook_is_the_task_instructions() -> None:
    manifest = (ROOT / "nanoagent.yaml").read_text(encoding="utf-8")
    block = manifest.split("    instructions: |-\n", 1)[1]
    instructions = "\n".join(line[6:] for line in block.rstrip("\n").split("\n"))
    assert instructions == (DATA / "handbook.md").read_text(encoding="utf-8").rstrip("\n")
    assert len(instructions.split()) <= 1500


def test_the_handbook_pins_its_source_and_states_the_toy_rules() -> None:
    """The house standard's pin test: URL, version dates, sha256, capture date and the two required sections."""
    handbook = (DATA / "handbook.md").read_text(encoding="utf-8")
    for pin in (
        "https://policy.ucop.edu/doc/3420365/BFB-G-28",
        "Issuance Date: 1/14/2026",
        "Effective Date: 7/1/2026",
        "8/27/26",
        "76e41572b9cabcc72a6537bb33dddff7dcc18a007c76f2f17bdca9b800629613",
        "2026-11-02",
        "our own paraphrase",
    ):
        assert pin in handbook, pin
    for heading in ("## Clarifications (toy rules)", "## Rules not in scope"):
        assert heading in handbook
    assert [f"**C{n} " in handbook for n in range(1, 13)] == [True] * 12


def test_the_schema_catches_broken_reports() -> None:
    good = report("san-diego-entomologist")
    lodging = {**good, "lines": [dict(good["lines"][1], amount_cents=1)]}
    assert any("nights x rate" in problem for problem in schema_problems(lodging))
    minutes = {**good, "total_trip_minutes": good["total_trip_minutes"] + 1}
    assert any("total_trip_minutes" in problem for problem in schema_problems(minutes))
    order = {**good, "lines": good["lines"][::-1]}
    assert "line ids are not unique and ascending" in schema_problems(order)
    assert schema_problems([]) and schema_problems({**good, "lines": "L01"})
    with pytest.raises(ValueError):
        local_minutes("2026-02-30T08:00")
