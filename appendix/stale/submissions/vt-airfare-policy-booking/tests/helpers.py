"""What the tests share: paths, the scenarios, the hand-written cases, and values built the way
NanoAgent's sandbox builds them (build_output from plain JSON)."""

import json
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import ScenarioInput, VtBookingOutput, VtScenario
from plugin import compute_compliant_booking
from plugin.fixtures import world

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "plugin" / "data"
TASK = "book-vt-trip"
SCENARIOS = [member.value for member in VtScenario]


def itinerary_of(first_flight, date):
    """The id of the one itinerary whose first segment is ``first_flight`` on ``date``, so tests name flights,
    not the seed-scattered ids."""
    found = [
        record["itinerary_id"]
        for record in world()["itineraries"].values()
        if world()["segments"][record["segment_ids"][0]]["flight"] == first_flight
        and world()["segments"][record["segment_ids"][0]]["depart_local"][:10] == date
    ]
    assert len(found) == 1, (first_flight, date, found)
    return found[0]


def case(scenario):
    """The hand-written case: {scenario, note, expected, broken: [{why, change, reason}]}."""
    return json.loads((ROOT / "tests" / "cases" / f"{scenario}.json").read_text(encoding="utf-8"))


def arguments(scenario):
    return build_output({"scenario": scenario}, ScenarioInput)


def reference(scenario):
    """The pinned reference, as NanoAgent pins it: the reference tool's output, built into its class."""
    return build_output(plain_output(compute_compliant_booking(arguments(scenario))), VtBookingOutput)


def verdict(scenario, output, *, pinned=True):
    """verify_task on a plain-JSON submission, with the reference pinned as in a real run."""
    return verifier.verify_task(
        TASK, arguments(scenario), build_output(output, VtBookingOutput), reference(scenario) if pinned else None, "."
    )
