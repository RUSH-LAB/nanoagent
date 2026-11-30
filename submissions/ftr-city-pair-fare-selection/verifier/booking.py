"""The book-federal-fare verdict, and the checks of its reference tool compute_federal_booking.

The verifier computes the correct answer itself (rules.oracle over the bundled fixtures) and checks the
submitted one against it in stages, each a list of constraints with stable ids (the reason codes):

0. answer key: the pinned reference equals the verifier's own oracle (else the plugin is broken);
1. referential integrity: the carrier holds an award on the trip's route (or sells the public offer);
2. internal consistency: the fields agree with the decision, the fare is a real fare of that carrier and
   type, the booked cabin is within the stated ceiling, the M&IE is within its possible range;
3. policy decision against the oracle: decision, cabin ceiling, award in effect, fare type, fare, M&IE.

A stage is checked only when every earlier stage holds. The message names the first failing constraint
and how many more fail. Shape problems (types, Enum values, missing or extra fields) never get here:
NanoAgent's build_output refuses them first, and ``shape_problem`` refuses them again when the verifier
is called directly.

``valid`` is strict: true only when every constraint holds. ``score`` in [0, 1] is partial credit for how
much of a coherent, eligible answer is right (see ``partial_score``): the fare (decision, carrier, fare
type and fare) weighs 0.6, the cabin ceiling 0.1 and the M&IE total 0.3 (null counts as a value: it is
the right M&IE at an OCONUS location); a fare from the right award but of the wrong type, or the right
fares but the wrong C8 call in either direction, earns 0.25 of the 0.6. Anything incoherent scores 0: an
unknown carrier (an integrity failure caps the score at 0), fields that disagree with the decision, or an
eligibility call on the wrong side of C2. A wrong value scores the same whichever way it is wrong.
"""

from fractions import Fraction

from .checks import UNEXPECTED, fixtures, plain, result
from .rules import (
    BUSINESS_OVER,
    CONTRACT_FARE_TYPES,
    ELIGIBLE,
    PREMIUM_ECONOMY_OVER,
    booked_cabin,
    contract_booking,
    in_effect,
    is_oconus_trip,
    lookup_codes,
    oracle,
)
from .world import awards, cabin_rank, route_key

TEXT = {
    "reference-matches-oracle": "The pinned answer key equals the verifier's own oracle",
    "carrier-known": "A contract carrier holds an award on the trip's route; a non-contract carrier sells the offer",
    "fields-match-decision": "not_eligible names nothing and 0 cents; a fare decision names a carrier and a matching fare type",
    "fare-matches-award": "The fare is that carrier's fare of that type on the route (or the offer's fare)",
    "cabin-within-ceiling": "The booked cabin is not above the stated max_authorizable_cabin",
    "mie-in-range": "M&IE is null where no rate exists, else between 0 and rate x calendar days",
    "decision-correct": "Eligibility (C2) and the non-contract exception (C8) give the decision",
    "cabin-ceiling-correct": "max_authorizable_cabin follows the time rule (C5)",
    "award-in-effect": "The fare comes from the award in effect on the travel date (C4)",
    "fare-type-correct": "The fare type follows C6-C8",
    "fare-correct": "The carrier and fare are those of the award in effect (or the offer)",
    "mie-correct": "The M&IE total follows C9",
}
COLUMNS = {"_CA": "ca_fare_cents", "YCA": "yca_fare_cents", "_CP": "cp_fare_cents", "_CB": "business_fare_cents"}


def verify_input(value):
    return result(True, "input is valid")  # a scenario Enum member is all the input there is


def verify_output(input_value, output_value, workspace):
    try:
        world, scenario = fixtures(plain(input_value)["scenario"])
        key = oracle(world, scenario)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")
    if plain(output_value) != key:
        return result(False, "compute_federal_booking differs from the verifier's oracle", expected=key)
    return result(True, "the answer key matches the verifier's oracle")


DECISIONS = ("use_contract_fare", "use_non_contract_fare", "not_eligible")
FARE_TYPES = ("_CA", "YCA", "_CP", "_CB", "non_contract")
CEILINGS = ("economy", "premium_economy", "business")
OUTPUT_FIELDS = ["carrier", "decision", "fare_cents", "fare_type", "max_authorizable_cabin", "mie_total_cents"]


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def shape_problem(given):
    """What is wrong with the submission's shape, or None.

    NanoAgent's build_output refuses these first, so a real run never reaches this check; it keeps the
    verifier self-guarding when it is called directly (extra or missing keys, a value outside an Enum,
    a wrong type) instead of failing deeper inside a stage.
    """
    if not isinstance(given, dict) or sorted(given) != OUTPUT_FIELDS:
        return "the output is not {" + ", ".join(OUTPUT_FIELDS) + "}"
    if given["decision"] not in DECISIONS:
        return f"decision {given['decision']!r} is not an FtrDecision ({', '.join(DECISIONS)})"
    if given["carrier"] is not None and not isinstance(given["carrier"], str):
        return "carrier is not a string or null"
    if given["fare_type"] is not None and given["fare_type"] not in FARE_TYPES:
        return f"fare_type {given['fare_type']!r} is not a FareType ({', '.join(FARE_TYPES)})"
    if not is_int(given["fare_cents"]):
        return "fare_cents is not an int"
    if given["max_authorizable_cabin"] is not None and given["max_authorizable_cabin"] not in CEILINGS:
        return f"max_authorizable_cabin {given['max_authorizable_cabin']!r} is not an AuthorizedCabin ({', '.join(CEILINGS)})"
    if given["mie_total_cents"] is not None and not is_int(given["mie_total_cents"]):
        return "mie_total_cents is not an int or null"
    return None


def verify_task(arguments, output, reference, workspace):
    try:
        world, scenario = fixtures(plain(arguments)["scenario"])
        key = oracle(world, scenario)
        pinned = None if reference is None else plain(reference)
        given = plain(output)
        problem = shape_problem(given)
        if problem is not None:
            return result(False, f"verifier-error: {problem}")
        return judge(world, scenario, key, pinned, given)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")


def judge(world, scenario, key, pinned, given):
    route = route_facts(world, scenario)
    stages = [
        [("reference-matches-oracle", lambda: reference_problem(key, pinned))],
        [("carrier-known", lambda: carrier_problem(route, scenario, given))],
        [
            ("fields-match-decision", lambda: fields_problem(given)),
            ("fare-matches-award", lambda: fare_match_problem(route, scenario, given)),
            ("cabin-within-ceiling", lambda: ceiling_consistency_problem(given)),
            ("mie-in-range", lambda: mie_range_problem(scenario, route, given)),
        ],
        [
            ("decision-correct", lambda: decision_problem(route, scenario, key, given)),
            ("cabin-ceiling-correct", lambda: ceiling_problem(route, scenario, key, given)),
            ("award-in-effect", lambda: award_problem(route, scenario, key, given)),
            ("fare-type-correct", lambda: fare_type_problem(route, scenario, key, given)),
            ("fare-correct", lambda: fare_problem(key, given)),
            ("mie-correct", lambda: mie_problem(scenario, route, key, given)),
        ],
    ]
    constraints, blocked = [], None
    for stage in stages:
        for identifier, check in stage:
            if blocked is not None:
                constraints.append(entry(identifier, None, None, None, f"not checked: {blocked} failed"))
                continue
            problem = check()
            if problem is None:
                constraints.append(entry(identifier, True, None, None, ""))
            else:
                constraints.append(entry(identifier, False, *problem))
        failed = [item for item in constraints if item["ok"] is False]
        if failed and blocked is None:
            blocked = failed[0]["id"]
    failed = [item for item in constraints if item["ok"] is False]
    states = {item["id"]: item["ok"] for item in constraints}
    parts = partial_score(route, scenario, key, given, states)
    score = round(float(sum(Fraction(part) for part in parts.values())), 4)
    if not failed:
        return result(True, f"the answer complies: {summary(given)}", score=1.0, constraints=constraints, expected=key, score_parts=parts)
    more = f" (+{len(failed) - 1} more)" if len(failed) > 1 else ""
    return result(
        False, f"{failed[0]['id']}: {failed[0]['message']}{more}", score=score, constraints=constraints, expected=key, score_parts=parts
    )


# Partial credit (see the module docstring): weights of the answer's three parts, as exact fractions.
WEIGHTS = {"fare": Fraction(3, 5), "cabin": Fraction(1, 10), "mie": Fraction(3, 10)}
FARE_PARTIAL = Fraction(5, 12)  # of the fare weight: 0.25 of the whole


def partial_score(route, scenario, key, given, states):
    """{part: credit as a float} for a coherent, eligible answer; every part 0.0 when the answer is incoherent
    (unknown carrier, fields against the decision) or calls eligibility (C2) the other way."""
    parts = dict.fromkeys(WEIGHTS, 0.0)
    if states["carrier-known"] is not True or states["fields-match-decision"] is not True:
        return parts
    if key["decision"] == "not_eligible" or given["decision"] == "not_eligible":
        # A coherent not_eligible answer equals the fixed one, so it is simply right or on the wrong side of C2.
        return dict.fromkeys(WEIGHTS, 0.0) if key["decision"] != given["decision"] else {part: float(weight) for part, weight in WEIGHTS.items()}
    if states["fare-matches-award"] is True and states["cabin-within-ceiling"] is True:
        parts["fare"] = float(WEIGHTS["fare"] * fare_credit(route, scenario, key, given))
    if states["cabin-within-ceiling"] is True and given["max_authorizable_cabin"] == key["max_authorizable_cabin"]:
        parts["cabin"] = float(WEIGHTS["cabin"])
    if states["mie-in-range"] is True and given["mie_total_cents"] == key["mie_total_cents"]:
        parts["mie"] = float(WEIGHTS["mie"])
    return parts


def fare_credit(route, scenario, key, given):
    """1 for the oracle's fare; FARE_PARTIAL for a fare of the award in effect of the wrong type, or for the
    wrong C8 call in either direction (the contract fare where the offer applies, or the offer where it does
    not); else 0 (another carrier's, an expired award's or an invented fare never reach here)."""
    booked = (given["decision"], given["carrier"], given["fare_type"], given["fare_cents"])
    if booked == (key["decision"], key["carrier"], key["fare_type"], key["fare_cents"]):
        return Fraction(1)
    if given["fare_type"] == "non_contract":
        return FARE_PARTIAL if key["fare_type"] in CONTRACT_FARE_TYPES else Fraction(0)
    right_award = route["booking"]["award"]
    if given["carrier"] == right_award["airline"] and award_problem(route, scenario, key, given) is None:
        return FARE_PARTIAL
    return Fraction(0)


def route_facts(world, scenario):
    """The trip's City Pair route, its awards, and the rate and booking facts the checks share."""
    codes = lookup_codes(world, scenario)
    meals = world["per_diem"][scenario["per_diem"]["location_id"]]["meals_usd"]
    return {
        "key": route_key(*codes),
        "awards": awards(world, *codes),
        "oconus": is_oconus_trip(world, scenario),
        "rate": None if meals is None else meals * 100,
        "booking": contract_booking(world, scenario) if scenario["traveler"]["employer_type"] in ELIGIBLE else None,
    }


def entry(identifier, ok, expected, actual, message):
    return {"id": identifier, "constraint": TEXT[identifier], "ok": ok, "expected": expected, "actual": actual, "message": message}


def summary(answer):
    if answer["decision"] == "not_eligible":
        return "not_eligible, nothing priced"
    mie = "no M&IE (OCONUS)" if answer["mie_total_cents"] is None else f"M&IE {answer['mie_total_cents']} cents"
    return (
        f"{answer['decision']} {answer['carrier']} {answer['fare_type']} {answer['fare_cents']} cents, "
        f"ceiling {answer['max_authorizable_cabin']}, {mie}"
    )


def reference_problem(key, pinned):
    if pinned is not None and pinned != key:
        return key, pinned, "the pinned answer key differs from the verifier's oracle, so the plugin itself is broken"
    return None


def carrier_problem(route, scenario, given):
    carrier, fare_type = given["carrier"], given["fare_type"]
    if carrier is None or fare_type is None:
        return None  # fields-match-decision judges a missing carrier
    if fare_type == "non_contract":
        offer = scenario["public_fare_offer"]
        if offer is None:
            return None, carrier, "there is no public fare offer on this trip, so no non-contract carrier to book"
        if carrier != offer["carrier"]:
            return offer["carrier"], carrier, f"the public fare offer is sold by {offer['carrier']}, not {carrier}"
        return None
    airlines = sorted({award["airline"] for award in route["awards"]})
    if carrier not in airlines:
        held = ", ".join(airlines) if airlines else "no carrier"
        return airlines, carrier, f"{carrier} holds no award on {route['key']} (the trip's route under C3); {held} does"
    return None


def fields_problem(given):
    decision, nulls = given["decision"], (given["carrier"], given["fare_type"], given["max_authorizable_cabin"], given["mie_total_cents"])
    if decision == "not_eligible":
        if nulls != (None, None, None, None) or given["fare_cents"] != 0:
            return None, None, "not_eligible prices nothing: carrier, fare_type, max_authorizable_cabin, mie_total_cents null and fare_cents 0"
        return None
    if given["carrier"] is None or given["fare_type"] is None or given["max_authorizable_cabin"] is None:
        return None, None, f"{decision} must name a carrier, a fare_type and a max_authorizable_cabin"
    if (decision == "use_non_contract_fare") != (given["fare_type"] == "non_contract"):
        return None, given["fare_type"], f"{decision} does not go with fare_type {given['fare_type']}"
    return None


def fare_match_problem(route, scenario, given):
    fare_type, carrier, cents = given["fare_type"], given["carrier"], given["fare_cents"]
    if fare_type is None:
        return None
    if fare_type == "non_contract":
        offer = scenario["public_fare_offer"]
        if offer is None:
            return None, cents, "there is no public fare offer on this trip, so no non-contract fare to match"
        if cents != offer["fare_cents"]:
            return offer["fare_cents"], cents, f"the offer's fare is {offer['fare_cents']} cents, not {cents}"
        return None
    sold = sorted({award[COLUMNS[fare_type]] for award in route["awards"] if award["airline"] == carrier} - {None})
    if not sold:
        return None, cents, f"{carrier} sells no {fare_type} fare on {route['key']}"
    if cents not in sold:
        listed = ", ".join(str(value) for value in sold)
        return sold, cents, f"{cents} cents is not {carrier}'s {fare_type} fare on {route['key']} ({listed} cents)"
    return None


def ceiling_consistency_problem(given):
    if given["fare_type"] is None or given["max_authorizable_cabin"] is None:
        return None
    cabin = booked_cabin(given["fare_type"])
    if cabin_rank(cabin) > cabin_rank(given["max_authorizable_cabin"]):
        return given["max_authorizable_cabin"], cabin, f"fare {given['fare_type']} books {cabin}, above the stated ceiling {given['max_authorizable_cabin']}"
    return None


def mie_range_problem(scenario, route, given):
    mie = given["mie_total_cents"]
    if mie is None:
        return None
    if route["rate"] is None:
        return None, mie, "the per diem location is OCONUS and has no M&IE rate, so mie_total_cents must be null"
    ceiling = route["rate"] * scenario["per_diem"]["calendar_days"]
    if not 0 <= mie <= ceiling:
        return ceiling, mie, f"{mie} cents is not between 0 and the rate {route['rate']} x {scenario['per_diem']['calendar_days']} days = {ceiling}"
    return None


def decision_problem(route, scenario, key, given):
    if given["decision"] == key["decision"]:
        return None
    employer = scenario["traveler"]["employer_type"]
    if key["decision"] == "not_eligible" or given["decision"] == "not_eligible":
        side = "may not" if key["decision"] == "not_eligible" else "may"
        return key["decision"], given["decision"], f"a {employer} traveler {side} use contract City Pair fares (C2)"
    offer, booking = scenario["public_fare_offer"], route["booking"]
    if offer is None:
        return key["decision"], given["decision"], "there is no public fare offer, so the contract fare is booked"
    total = offer["fare_cents"] + offer["added_trip_costs_cents"]
    facts = (
        f"offer {offer['fare_cents']} cents (+{offer['added_trip_costs_cents']} added costs = {total}), "
        f"restricted_to_government {str(offer['restricted_to_government']).lower()}, "
        f"contract {booking['fare_type']} {booking['fare_cents']} cents in {booking['cabin']}"
    )
    verdict = "all C8 conditions hold" if key["decision"] == "use_non_contract_fare" else "C8 does not hold"
    return key["decision"], given["decision"], f"{facts}: {verdict}"


def ceiling_reason(route, scenario):
    minutes = scenario["scheduled_journey_minutes"]
    if not route["oconus"]:
        return f"both endpoints are in CONUS, so economy whatever the {minutes} scheduled minutes"
    if minutes > BUSINESS_OVER:
        return f"OCONUS and scheduled journey {minutes} min (stopovers included) > {BUSINESS_OVER}"
    if minutes > PREMIUM_ECONOMY_OVER:
        return f"OCONUS and scheduled journey {minutes} min (stopovers included) > {PREMIUM_ECONOMY_OVER} but not > {BUSINESS_OVER}"
    return f"OCONUS but scheduled journey {minutes} min (stopovers included) is not > {PREMIUM_ECONOMY_OVER}"


def ceiling_problem(route, scenario, key, given):
    if given["max_authorizable_cabin"] == key["max_authorizable_cabin"]:
        return None
    if key["max_authorizable_cabin"] is None:
        return None  # decision-correct already reports a not_eligible traveler
    return key["max_authorizable_cabin"], given["max_authorizable_cabin"], (
        f"ceiling {given['max_authorizable_cabin']} instead of {key['max_authorizable_cabin']}: {ceiling_reason(route, scenario)}"
    )


def award_problem(route, scenario, key, given):
    """A contract fare that only an award outside its dates sells."""
    fare_type = given["fare_type"]
    if fare_type not in CONTRACT_FARE_TYPES or route["booking"] is None:
        return None
    date = scenario["travel_date"]
    matching = [a for a in route["awards"] if a["airline"] == given["carrier"] and a[COLUMNS[fare_type]] == given["fare_cents"]]
    if not matching or any(in_effect(award, date) for award in matching):
        return None
    used, right = matching[0], route["booking"]["award"]
    return right["airline"], given["carrier"], (
        f"{used['airline']}'s award on {route['key']} runs {used['effective_date']} to {used['expiration_date']}; travel on {date} "
        f"falls under {right['airline']}'s award ({right['effective_date']} to {right['expiration_date']})"
    )


def fare_type_reason(scenario, booking):
    award, cabin = booking["award"], booking["cabin"]
    parts = [f"requested {scenario['requested_cabin']}, ceiling {booking['ceiling']}, so {booking['wanted']}"]
    if cabin != booking["wanted"]:
        parts.append(f"{award['airline']}'s award has no fare in {booking['wanted']}, so step down to {cabin}")
    if cabin == "economy":
        if not scenario["ca_seats_available"]:
            parts.append("no _CA seats available, so YCA")
        elif award["ca_fare_cents"] is None:
            parts.append(f"{award['airline']} has no _CA fare on this route, so YCA")
        else:
            parts.append(f"_CA seats available and {award['airline']}'s _CA is {award['ca_fare_cents']} cents, so _CA")
    return "; ".join(parts)


def fare_type_problem(route, scenario, key, given):
    if given["fare_type"] == key["fare_type"] or key["fare_type"] in (None, "non_contract") or given["fare_type"] == "non_contract":
        return None  # decision-correct judges a not_eligible traveler and the non-contract exception
    return key["fare_type"], given["fare_type"], (
        f"fare type {given['fare_type']} instead of {key['fare_type']}: {fare_type_reason(scenario, route["booking"])}"
    )


def fare_problem(key, given):
    """A backstop: a carrier and fare that the earlier checks let through but the oracle did not book.
    Because exactly one award is in effect per trip (C4), carrier-known, fare-matches-award, award-in-effect
    and fare-type-correct together already force the oracle's carrier and fare, so this is never the first
    failure; it fails alongside those (a test pins both facts) and would catch any loosening of them."""
    if (given["carrier"], given["fare_cents"]) == (key["carrier"], key["fare_cents"]):
        return None
    return [key["carrier"], key["fare_cents"]], [given["carrier"], given["fare_cents"]], (
        f"{given['carrier']} {given['fare_cents']} cents instead of {key['carrier']} {key['fare_cents']} cents"
    )


def mie_problem(scenario, route, key, given):
    if given["mie_total_cents"] == key["mie_total_cents"]:
        return None
    if key["decision"] == "not_eligible":
        return None  # decision-correct already reports it
    if key["mie_total_cents"] is None:
        return None, given["mie_total_cents"], "the per diem location is OCONUS, so mie_total_cents is null"
    facts = scenario["per_diem"]
    minutes, days, rate = facts["travel_status_minutes"], facts["calendar_days"], route["rate"]
    if minutes <= 720:
        why = f"travel status {minutes} min is not more than 720, so no M&IE"
    elif minutes < 1440:
        why = f"travel status {minutes} min is more than 12 but less than 24 hours: 75% of {rate} x {days} calendar days"
    else:
        why = f"travel status {minutes} min is 24 hours or more: 75% of {rate} on the first and last days, {rate} on {days - 2} days between"
    return key["mie_total_cents"], given["mie_total_cents"], f"{given['mie_total_cents']} cents instead of {key['mie_total_cents']}: {why}"
