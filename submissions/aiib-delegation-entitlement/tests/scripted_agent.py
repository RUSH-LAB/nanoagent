"""A scripted agent with no LLM, written from the handbook (src/plugin/data/handbook.md) alone: it imports
nothing of the plugin's rules. It follows the step plan through a ``call(tool, arguments)`` function and
returns the submission it would make, so the tests can run each scenario end to end."""

LADDER = ["economy", "business", "first"]
ALWAYS_BUSINESS = {"president", "vice_president", "executive_committee", "ceiu_head"}
MANAGER_OR_ABOVE = {"president", "vice_president", "director_general", "director", "manager"}  # C7's ladder, first five
FARE_FIELD = {"economy": "economy_fare_cents", "business": "business_fare_cents", "first": "first_fare_cents"}


def entitled(person, member, itinerary):
    if person["senior_role"] in ALWAYS_BUSINESS:  # C3a
        return "business"
    if member["trip_purpose"] == "training":  # C3b
        return "economy"
    in_air = sum(segment["in_air_minutes"] for segment in itinerary["segments"])  # C1: layovers never count
    return "business" if in_air >= 240 else "economy"  # C2, C3c


def approver(people, units, person):
    president = next(pid for pid, other in people.items() if other["senior_role"] == "president")
    heads = {unit["head_id"] for unit in units.values()}
    boss = people[person["reports_to"]]
    if person["senior_role"] == "vice_president" or (person["person_id"] in heads and boss["senior_role"] == "president"):
        return president
    while boss["grade"] not in MANAGER_OR_ABOVE:  # C7 walk-up
        boss = people[boss["reports_to"]]
    return boss["person_id"]


def differential(itinerary, requested, entitled, levels):
    """C11: the requested cabin's fare minus the entitled cabin's on the traveler's own itinerary; None without an upgrade."""
    if levels == 0:
        return None
    return itinerary[FARE_FIELD[requested]] - itinerary[FARE_FIELD[entitled]]


def run(scenario, call):
    """(the tool calls made, in order, as (tool, arguments); the submission)."""
    calls = [("get_trip_request", {"scenario": scenario})]
    request = call(*calls[-1])
    ids = list(dict.fromkeys(member["itinerary_id"] for member in request["travelers"]))
    calls.append(("get_itineraries", {"itinerary_ids": ids}))
    itineraries = {item["itinerary_id"]: item for item in call(*calls[-1])["itineraries"]}
    people = {person["person_id"]: person for person in request["people"]}
    units = {unit["unit_id"]: unit for unit in request["units"]}
    entries = []
    for member in request["travelers"]:
        person, itinerary = people[member["traveler_id"]], itineraries[member["itinerary_id"]]
        cabin = entitled(person, member, itinerary)
        levels = max(0, LADDER.index(member["requested_cabin"]) - LADDER.index(cabin))
        planning = request["planning_unit"]
        entries.append(
            {
                "traveler_id": member["traveler_id"],
                "entitled_cabin": cabin,
                "requested_cabin_allowed": levels == 0,
                "upgrade_levels": levels,
                "upgrade_approver_role": "TAA_WITH_BU_HEAD" if levels else None,
                "funding_restriction": "TRAVELER_PAYS_DIFFERENTIAL" if levels else None,
                "cost_differential_cents": differential(itinerary, member["requested_cabin"], cabin, levels),
                "pre_trip_approver_id": approver(people, units, person),
                "budget_holder_approver_id": None if person["business_unit"] == planning else units[planning]["budget_holder_id"],
            }
        )
    return calls, {"travelers": entries}
