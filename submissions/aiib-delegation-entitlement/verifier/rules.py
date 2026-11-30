"""The AIIB Directive on Official Travel (ILF-2024-005) as this plugin's toy handbook states it
(src/plugin/data/handbook.md): the oracle that the reference tool and the verifier both run on the
bundled fixtures, plus the views the tools show.

Byte-identical in src/plugin/ and verifier/ (a test checks the two copies), so it keeps to the
verifier's pure-stdlib rules. Every function is a pure function of the fixtures and one scenario.
"""

import json
from pathlib import Path

from .world import itinerary_segments

LADDER = ("economy", "business", "first")  # this policy's cabin ladder, lowest first
BUSINESS_FROM = 240  # cumulative in-air minutes from which a mission traveler is entitled to business
ALWAYS_BUSINESS = ("president", "vice_president", "executive_committee", "ceiu_head")  # section 5.2.6
GRADES = (
    "president",
    "vice_president",
    "director_general",
    "director",
    "manager",
    "senior_professional",
    "professional",
    "associate",
)  # highest first; Manager grade or above is the first five
UPGRADE_APPROVER = "TAA_WITH_BU_HEAD"
TRAVELER_PAYS = "TRAVELER_PAYS_DIFFERENTIAL"
ORG_TABLES = {
    "people": ("person_id", "name", "title", "grade", "business_unit", "reports_to", "senior_role"),
    "units": ("unit_id", "name", "head_id", "budget_holder_id"),
}


def load_org(data_dir):
    """The org chart under ``data_dir``: {"people": {id: person}, "units": {id: unit}}."""
    org = {}
    for table, keys in ORG_TABLES.items():
        records = json.loads((Path(data_dir) / f"{table}.json").read_text(encoding="utf-8"))
        org[table] = {record[keys[0]]: record for record in records}
    return org


def org_problems(world):
    """Every way the org chart breaks ORG_TABLES or its own invariants."""
    problems = []
    for table, keys in ORG_TABLES.items():
        for record_id, record in world[table].items():
            if tuple(record) != keys:
                problems.append(f"{table} {record_id}: keys {list(record)} are not {list(keys)}")
    people, units = world["people"], world["units"]
    presidents = [pid for pid, person in people.items() if person["senior_role"] == "president"]
    if len(presidents) != 1:
        problems.append(f"there must be exactly one president, not {presidents}")
    for pid, person in people.items():
        if person["grade"] not in GRADES:
            problems.append(f"{pid}: unknown grade {person['grade']}")
        if person["business_unit"] not in units:
            problems.append(f"{pid}: unknown unit {person['business_unit']}")
        if (person["reports_to"] is None) != (person["senior_role"] == "president"):
            problems.append(f"{pid}: only the president reports to no one")
        if person["reports_to"] is not None and person["reports_to"] not in people:
            problems.append(f"{pid}: reports to unknown {person['reports_to']}")
            continue
        try:
            chain(world, pid)  # every chain ends at the President; a loop would never end
        except LookupError:
            pass  # a later link is unknown: reported when its own record is checked
        except ValueError as error:
            problems.append(str(error))
    for uid, unit in units.items():
        for key in ("head_id", "budget_holder_id"):
            if unit[key] not in people or people[unit[key]]["business_unit"] != uid:
                problems.append(f"unit {uid}: {key} {unit[key]} is not a person of the unit")
    return problems


def president_id(world):
    """The President's person id; LookupError (never a bare StopIteration) when the chart has none."""
    presidents = [pid for pid, person in sorted(world["people"].items()) if person["senior_role"] == "president"]
    if not presidents:
        raise LookupError("no person has senior_role president")
    return presidents[0]


def chain(world, person_id):
    """Everyone ``person_id`` reports to, nearest first, up to the President; ValueError when the chain
    loops instead of ending (never on the bundled fixtures, which org_problems checks)."""
    above, current = [], world["people"][person_id]["reports_to"]
    while current is not None:
        if current == person_id or current in above:
            raise ValueError(f"{person_id}: the reports_to chain loops through {current} and never reaches the President")
        above.append(current)
        current = world["people"][current]["reports_to"]
    return above


def heads_unit(world, person_id):
    return any(unit["head_id"] == person_id for unit in world["units"].values())


def manager_grade_or_above(grade):
    """Section 4.1.2's "at least Manager grade": the grade is manager or higher on the GRADES ladder."""
    return GRADES.index(grade) <= GRADES.index("manager")


def fare_cents(world, itinerary_id, cabin):
    """The itinerary's fare for ``cabin`` in cents; ValueError when it sells no such cabin (never on the bundled
    fixtures, where every requested cabin is sold: a test checks)."""
    fare = world["itineraries"][itinerary_id]["fares_cents"][cabin]
    if fare is None:
        raise ValueError(f"itinerary {itinerary_id} sells no {cabin} fare")
    return fare


def cost_differential(world, itinerary_id, requested, entitled):
    """C11: what the traveler pays for an upgrade, the requested cabin's fare minus the entitled cabin's; None
    when the request is at or below the entitlement."""
    if upgrade_levels(requested, entitled) == 0:
        return None
    return fare_cents(world, itinerary_id, requested) - fare_cents(world, itinerary_id, entitled)


def cumulative_in_air(world, itinerary_id):
    """The one-way journey's cumulative flight time: every segment's in-air minutes, layovers excluded."""
    return sum(segment["in_air_minutes"] for segment in itinerary_segments(world, world["itineraries"][itinerary_id]))


def entitled_cabin(senior_role, trip_purpose, in_air_minutes):
    """Section 5.2: the named senior roles always business (the President's "business or above" fixed at
    business); else a training participant economy; else business from BUSINESS_FROM minutes."""
    if senior_role in ALWAYS_BUSINESS:
        return "business"
    if trip_purpose == "training":
        return "economy"
    return "business" if in_air_minutes >= BUSINESS_FROM else "economy"


def upgrade_levels(requested, entitled):
    return max(0, LADDER.index(requested) - LADDER.index(entitled))


def approver_basis(world, person_id):
    """(the Travel Approving Authority's id, why): section 4.1.1, else 4.1.2 walking up past supervisors
    below Manager grade."""
    person = world["people"][person_id]
    if person["reports_to"] is None:
        if person["senior_role"] == "president":
            raise ValueError(f"{person_id} is the President, whose own travel is out of scope")
        raise ValueError(f"{person_id} reports to no one but is not the President, so has no TAA")
    boss = world["people"][person["reports_to"]]
    if person["senior_role"] == "vice_president":
        return president_id(world), "vice_president"
    if heads_unit(world, person_id) and boss["senior_role"] == "president":
        return president_id(world), "unit_head_reporting_to_president"
    skipped = []
    for above in chain(world, person_id):
        if manager_grade_or_above(world["people"][above]["grade"]):
            return above, ("walked_up" if skipped else "direct_supervisor")
        skipped.append(above)
    raise ValueError(f"{person_id} reports to no one of Manager grade")


def pre_trip_approver(world, person_id):
    return approver_basis(world, person_id)[0]


def budget_holder_approver(world, scenario, person_id):
    """Section 4.1.6: travel on behalf of another unit also needs the planning unit's Budget Holder."""
    if world["people"][person_id]["business_unit"] == scenario["planning_unit"]:
        return None
    return world["units"][scenario["planning_unit"]]["budget_holder_id"]


def entitlement(world, scenario, member):
    """One traveler's correct entry, as the task output's plain JSON."""
    person = world["people"][member["traveler_id"]]
    entitled = entitled_cabin(person["senior_role"], member["trip_purpose"], cumulative_in_air(world, member["itinerary_id"]))
    levels = upgrade_levels(member["requested_cabin"], entitled)
    return {
        "traveler_id": member["traveler_id"],
        "entitled_cabin": entitled,
        "requested_cabin_allowed": levels == 0,
        "upgrade_levels": levels,
        "upgrade_approver_role": UPGRADE_APPROVER if levels > 0 else None,
        "funding_restriction": TRAVELER_PAYS if levels > 0 else None,
        "cost_differential_cents": cost_differential(world, member["itinerary_id"], member["requested_cabin"], entitled),
        "pre_trip_approver_id": pre_trip_approver(world, member["traveler_id"]),
        "budget_holder_approver_id": budget_holder_approver(world, scenario, member["traveler_id"]),
    }


def oracle(world, scenario):
    """The one correct output for ``scenario``: every traveler's entry, in the delegation's order."""
    return {"travelers": [entitlement(world, scenario, member) for member in scenario["travelers"]]}


def trip_request(world, scenario):
    """The trip request get_trip_request shows: the scenario's facts and the org chart it needs (the
    travelers and everyone above them, and the planning unit's Budget Holder), never an answer."""
    shown = set()
    for member in scenario["travelers"]:
        shown.update([member["traveler_id"], *chain(world, member["traveler_id"])])
    shown.add(world["units"][scenario["planning_unit"]]["budget_holder_id"])
    units = sorted({world["people"][pid]["business_unit"] for pid in shown} | {scenario["planning_unit"]})
    return {
        "scenario": scenario["scenario"],
        "request_text": scenario["request_text"],
        "request_date": scenario["request_date"],
        "mission": scenario["mission"],
        "planning_unit": scenario["planning_unit"],
        "travelers": [dict(member) for member in scenario["travelers"]],
        "people": [dict(world["people"][pid]) for pid in sorted(shown)],
        "units": [dict(world["units"][uid]) for uid in units],
    }


def itinerary_record(world, itinerary_id):
    """The itinerary as get_itineraries shows it: its flights, layovers, elapsed time and the fares of the
    policy's three cabins (premium economy is not in this policy and never shown)."""
    itinerary = world["itineraries"][itinerary_id]
    fares = itinerary["fares_cents"]
    return {
        "itinerary_id": itinerary_id,
        "segments": [
            {key: segment[key] for key in ("flight", "origin", "destination", "depart_local", "arrive_local", "in_air_minutes")}
            for segment in itinerary_segments(world, itinerary)
        ],
        "layover_minutes": list(itinerary["layover_minutes"]),
        "total_elapsed_minutes": itinerary["total_elapsed_minutes"],
        "economy_fare_cents": fares["economy"],
        "business_fare_cents": fares["business"],
        "first_fare_cents": fares["first"],
    }
