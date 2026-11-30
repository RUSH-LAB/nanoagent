"""The oracle's rules at every threshold, exactly at the limit and one unit past it, the order of the
class-of-travel rules, the approver walk-up on a small synthetic org chart, and the brief's section 11
cross-policy row re-based on AIIB."""

import pytest

from plugin.rules import (
    approver_basis,
    budget_holder_approver,
    chain,
    cost_differential,
    cumulative_in_air,
    entitled_cabin,
    entitlement,
    fare_cents,
    manager_grade_or_above,
    org_problems,
    president_id,
    trip_request,
    upgrade_levels,
)
from plugin.tools_dev.worldgen import itinerary, segment

AIRPORTS = {
    "PEK": {"code": "PEK", "timezone": "Asia/Shanghai"},
    "TAS": {"code": "TAS", "timezone": "Asia/Tashkent"},
    "LHR": {"code": "LHR", "timezone": "Europe/London"},
}
FARES = {"economy": 100, "premium_economy": None, "business": 300, "first": None}
FARES_WITH_FIRST = {"economy": 100, "premium_economy": None, "business": 300, "first": 700}


def person(pid, grade, unit, boss, role="none"):
    return {
        "person_id": pid,
        "name": pid,
        "title": pid,
        "grade": grade,
        "business_unit": unit,
        "reports_to": boss,
        "senior_role": role,
    }


PEOPLE = [
    person("A1", "president", "OP", None, "president"),
    person("B1", "vice_president", "VP", "A1", "vice_president"),
    person("C1", "director_general", "SEC", "A1"),  # heads SEC, reports to the President, no senior role
    person("C2", "director_general", "DEP", "B1"),  # heads DEP, reports to a VP
    person("C3", "director", "OP", "A1"),  # reports to the President, heads nothing
    person("D1", "manager", "DEP", "C2"),
    person("E1", "senior_professional", "DEP", "D1"),
    person("E2", "professional", "DEP", "E1"),
    person("E3", "associate", "DEP", "E2"),  # two supervisors below Manager grade
    person("X1", "director_general", "RSK", "A1", "executive_committee"),
]
UNITS = {
    "OP": {"unit_id": "OP", "name": "OP", "head_id": "A1", "budget_holder_id": "A1"},
    "VP": {"unit_id": "VP", "name": "VP", "head_id": "B1", "budget_holder_id": "B1"},
    "SEC": {"unit_id": "SEC", "name": "SEC", "head_id": "C1", "budget_holder_id": "C1"},
    "DEP": {"unit_id": "DEP", "name": "DEP", "head_id": "C2", "budget_holder_id": "D1"},
    "RSK": {"unit_id": "RSK", "name": "RSK", "head_id": "X1", "budget_holder_id": "X1"},
}


def world_of(*legs_by_id, fares=FARES):
    """A world whose itineraries are each (id, [(origin, destination, depart_local, minutes)])."""
    segments, itineraries = {}, {}
    for itinerary_id, legs in legs_by_id:
        records = []
        for origin, destination, depart, minutes in legs:
            record = segment(AIRPORTS, f"S{len(segments) + 1}", "N8 1", "N8", "N8", origin, destination, depart, minutes)
            segments[record["segment_id"]] = record
            records.append(record)
        itineraries[itinerary_id] = itinerary(itinerary_id, records, fares)
    return {
        "segments": segments,
        "itineraries": itineraries,
        "people": {item["person_id"]: item for item in PEOPLE},
        "units": UNITS,
    }


@pytest.mark.parametrize(
    ("role", "purpose", "minutes", "cabin"),
    [
        ("none", "mission", 239, "economy"),
        ("none", "mission", 240, "business"),  # exactly four hours qualifies
        ("none", "mission", 0, "economy"),
        ("none", "training", 240, "economy"),
        ("none", "training", 780, "economy"),
        ("president", "mission", 30, "business"),  # "business or above", fixed at business
        ("vice_president", "mission", 30, "business"),
        ("executive_committee", "mission", 239, "business"),
        ("ceiu_head", "mission", 1, "business"),
        ("vice_president", "training", 30, "business"),  # s. 5.2.2 overrides only s. 5.2.1
        ("ceiu_head", "training", 600, "business"),
    ],
)
def test_entitled_cabin(role: str, purpose: str, minutes: int, cabin: str) -> None:
    assert entitled_cabin(role, purpose, minutes) == cabin


@pytest.mark.parametrize(
    ("requested", "entitled", "levels"),
    [
        ("economy", "economy", 0),
        ("business", "economy", 1),
        ("first", "economy", 2),
        ("economy", "business", 0),  # below entitlement: allowed, no upgrade
        ("business", "business", 0),
        ("first", "business", 1),
    ],
)
def test_upgrade_levels(requested: str, entitled: str, levels: int) -> None:
    assert upgrade_levels(requested, entitled) == levels


@pytest.mark.parametrize(
    ("grade", "manager"),
    [
        ("president", True),
        ("vice_president", True),
        ("director_general", True),
        ("director", True),
        ("manager", True),  # exactly Manager grade qualifies
        ("senior_professional", False),  # one step below does not
        ("professional", False),
        ("associate", False),
    ],
)
def test_manager_grade_or_above_is_derived_from_the_grade_ladder(grade: str, manager: bool) -> None:
    assert manager_grade_or_above(grade) is manager


@pytest.mark.parametrize(
    ("requested", "entitled", "differential"),
    [
        ("economy", "economy", None),
        ("business", "economy", 200),  # 300 - 100
        ("first", "economy", 600),  # 700 - 100, two levels in one amount
        ("first", "business", 400),  # 700 - 300
        ("economy", "business", None),  # below the entitlement: nothing to pay
        ("business", "business", None),
    ],
)
def test_cost_differential_is_requested_fare_minus_entitled_fare(requested: str, entitled: str, differential: int | None) -> None:
    world = world_of(("I1", [("PEK", "TAS", "2027-01-01T10:30", 100)]), fares=FARES_WITH_FIRST)
    assert cost_differential(world, "I1", requested, entitled) == differential


def test_a_cabin_the_itinerary_does_not_sell_is_refused_not_priced() -> None:
    world = world_of(("I1", [("PEK", "TAS", "2027-01-01T10:30", 100)]))  # no first class
    assert fare_cents(world, "I1", "business") == 300
    with pytest.raises(ValueError, match="sells no first fare"):
        cost_differential(world, "I1", "first", "economy")


def test_cumulative_flight_time_adds_legs_and_skips_layovers() -> None:
    world = world_of(
        ("I1", [("PEK", "TAS", "2027-01-01T10:30", 150), ("TAS", "LHR", "2027-01-01T15:00", 90)]),
        ("I2", [("PEK", "TAS", "2027-01-01T10:30", 239)]),
    )
    assert world["itineraries"]["I1"]["total_elapsed_minutes"] > 240
    assert cumulative_in_air(world, "I1") == 240
    assert cumulative_in_air(world, "I2") == 239


@pytest.mark.parametrize(
    ("traveler", "approver", "basis"),
    [
        ("B1", "A1", "vice_president"),
        ("C1", "A1", "unit_head_reporting_to_president"),
        ("X1", "A1", "unit_head_reporting_to_president"),
        ("C2", "B1", "direct_supervisor"),  # a unit head who reports to a VP
        ("C3", "A1", "direct_supervisor"),  # reports to the President but heads nothing: still the President, by s. 4.1.2
        ("D1", "C2", "direct_supervisor"),
        ("E1", "D1", "direct_supervisor"),
        ("E2", "D1", "walked_up"),
        ("E3", "D1", "walked_up"),
    ],
)
def test_the_travel_approving_authority(traveler: str, approver: str, basis: str) -> None:
    assert approver_basis(world_of(), traveler) == (approver, basis)


def test_the_presidents_own_trip_is_out_of_scope() -> None:
    with pytest.raises(ValueError, match="out of scope"):
        approver_basis(world_of(), "A1")


def test_budget_holder_only_for_another_unit() -> None:
    world = world_of()
    assert budget_holder_approver(world, {"planning_unit": "DEP"}, "E3") is None
    assert budget_holder_approver(world, {"planning_unit": "DEP"}, "B1") == "D1"
    assert budget_holder_approver(world, {"planning_unit": "SEC"}, "E1") == "C1"


def test_section_11_cross_policy_row_for_aiib() -> None:
    """Leg 1 360 min, layover 90, leg 2 420 min: 780 cumulative in-air minutes >= 240, so a staff member
    with no senior role on a mission is entitled to business (HKBU's grade (d) row said economy)."""
    world = world_of(("I11", [("PEK", "TAS", "2027-04-19T10:30", 360), ("TAS", "LHR", "2027-04-19T15:00", 420)]))
    record = world["itineraries"]["I11"]
    assert record["layover_minutes"] == [90] and record["total_elapsed_minutes"] == 870
    member = {"traveler_id": "E3", "trip_purpose": "mission", "requested_cabin": "business", "itinerary_id": "I11"}
    got = entitlement(world, {"planning_unit": "DEP"}, member)
    assert got["entitled_cabin"] == "business" and got["upgrade_levels"] == 0 and got["cost_differential_cents"] is None
    training = entitlement(world, {"planning_unit": "DEP"}, {**member, "trip_purpose": "training"})
    assert training["entitled_cabin"] == "economy" and training["funding_restriction"] == "TRAVELER_PAYS_DIFFERENTIAL"
    assert training["cost_differential_cents"] == 200


def test_the_trip_request_shows_the_chain_up_to_the_president() -> None:
    world = world_of(("I1", [("PEK", "TAS", "2027-01-01T10:30", 100)]))
    scenario = {
        "scenario": "synthetic",
        "request_text": "",
        "request_date": "2027-01-01",
        "mission": "m",
        "planning_unit": "SEC",
        "travelers": [{"traveler_id": "E3", "trip_purpose": "mission", "requested_cabin": "economy", "itinerary_id": "I1"}],
    }
    shown = trip_request(world, scenario)
    assert [item["person_id"] for item in shown["people"]] == ["A1", "B1", "C1", "C2", "D1", "E1", "E2", "E3"]
    assert [item["unit_id"] for item in shown["units"]] == ["DEP", "OP", "SEC", "VP"]


def test_a_senior_training_participant_keeps_business_and_needs_no_upgrade() -> None:
    """Rule 5 overrides only rule 4 (C3a before C3b): a Vice President enrolled as a training participant on
    a 30-minute hop is still entitled to business, so asking for business is no upgrade and first is one step."""
    world = world_of(("I1", [("PEK", "TAS", "2027-01-01T10:30", 30)]), fares=FARES_WITH_FIRST)
    member = {"traveler_id": "B1", "trip_purpose": "training", "requested_cabin": "business", "itinerary_id": "I1"}
    got = entitlement(world, {"planning_unit": "DEP"}, member)
    assert got["entitled_cabin"] == "business" and got["requested_cabin_allowed"] is True and got["upgrade_levels"] == 0
    assert got["upgrade_approver_role"] is None and got["funding_restriction"] is None
    first = entitlement(world, {"planning_unit": "DEP"}, {**member, "requested_cabin": "first"})
    assert first["upgrade_levels"] == 1 and first["requested_cabin_allowed"] is False and first["cost_differential_cents"] == 400
    assert first["upgrade_approver_role"] == "TAA_WITH_BU_HEAD" and first["funding_restriction"] == "TRAVELER_PAYS_DIFFERENTIAL"


def test_a_request_below_the_entitlement_is_allowed_with_no_upgrade_fields() -> None:
    world = world_of(("I1", [("PEK", "TAS", "2027-01-01T10:30", 240)]))
    member = {"traveler_id": "E3", "trip_purpose": "mission", "requested_cabin": "economy", "itinerary_id": "I1"}
    got = entitlement(world, {"planning_unit": "DEP"}, member)
    assert got["entitled_cabin"] == "business" and got["requested_cabin_allowed"] is True and got["upgrade_levels"] == 0
    assert got["upgrade_approver_role"] is None and got["funding_restriction"] is None


def test_two_level_upgrade_on_a_short_flight() -> None:
    world = world_of(("I1", [("PEK", "TAS", "2027-01-01T10:30", 239)]), fares=FARES_WITH_FIRST)
    member = {"traveler_id": "E1", "trip_purpose": "mission", "requested_cabin": "first", "itinerary_id": "I1"}
    got = entitlement(world, {"planning_unit": "DEP"}, member)
    assert got["entitled_cabin"] == "economy" and got["upgrade_levels"] == 2 and got["requested_cabin_allowed"] is False
    assert got["cost_differential_cents"] == 600  # first 700 minus economy 100: one amount for two levels


def looped_world():
    """The synthetic chart with E1 reporting to E3: E3 -> E2 -> E1 -> E3 never reaches the President."""
    world = world_of()
    people = {pid: dict(record) for pid, record in world["people"].items()}
    people["E1"]["reports_to"] = "E3"
    return {**world, "people": people}


def test_a_reports_to_cycle_is_refused_not_walked_forever() -> None:
    world = looped_world()
    with pytest.raises(ValueError, match="loops through"):
        chain(world, "E3")
    with pytest.raises(ValueError, match="loops through"):
        approver_basis(world, "E2")
    assert chain(world, "D1") == ["C2", "B1", "A1"]  # the rest of the chart still works
    assert [problem for problem in org_problems(world) if "loops through" in problem] == [
        "E1: the reports_to chain loops through E1 and never reaches the President",
        "E2: the reports_to chain loops through E2 and never reaches the President",
        "E3: the reports_to chain loops through E3 and never reaches the President",
    ]


def test_org_problems_name_every_broken_invariant() -> None:
    world = world_of()
    assert org_problems(world) == []
    people = {pid: dict(record) for pid, record in world["people"].items()}
    units = {uid: dict(record) for uid, record in world["units"].items()}
    people["E3"]["reports_to"] = None  # a second root who is not the President
    people["D1"]["grade"] = "head_of_everything"  # not on the ladder
    people["E2"]["reports_to"] = "Z9"  # unknown supervisor
    units["DEP"]["budget_holder_id"] = "C1"  # a Budget Holder from another unit
    units["SEC"]["head_id"] = "Z8"  # a head who does not exist
    problems = org_problems({**world, "people": people, "units": units})
    assert problems == [
        "D1: unknown grade head_of_everything",
        "E2: reports to unknown Z9",
        "E3: only the president reports to no one",
        "unit SEC: head_id Z8 is not a person of the unit",
        "unit DEP: budget_holder_id C1 is not a person of the unit",
    ]
    two = {pid: dict(record) for pid, record in world["people"].items()}
    two["C3"]["senior_role"] = "president"
    assert "there must be exactly one president, not ['A1', 'C3']" in org_problems({**world, "people": two})


def test_a_chart_without_a_president_is_a_lookup_error_not_a_bare_stop_iteration() -> None:
    """president_id must raise something the verifier's UNEXPECTED tuple catches, never a bare StopIteration."""
    world = world_of()
    people = {pid: dict(record) for pid, record in world["people"].items()}
    people["A1"]["senior_role"] = "none"
    with pytest.raises(LookupError, match="no person has senior_role president"):
        president_id({**world, "people": people})


def test_a_root_who_is_not_the_president_is_named_as_such() -> None:
    world = world_of()
    people = {pid: dict(record) for pid, record in world["people"].items()}
    people["D1"]["reports_to"] = None  # a second root, below the President
    with pytest.raises(ValueError, match="D1 reports to no one but is not the President"):
        approver_basis({**world, "people": people}, "D1")
