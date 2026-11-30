"""The book-vt-trip verdict, and the checks of its reference tool compute_compliant_booking.

The verifier computes the correct booking itself (rules.oracle over the bundled fixtures) and checks the
submitted one against it in stages, each a list of constraints with stable ids (the reason codes):

0. answer key: the pinned reference equals the verifier's own oracle (else the plugin is broken);
1. referential integrity: the itinerary exists and serves this trip;
2. internal consistency: the fields agree with the decision, the cabin is sold, the amount fits the fare,
   no list repeats an entry;
3. policy decision against the oracle: decision, departure airport, Fly America, cabin, itinerary, amount;
4. documents and disallowed items against the oracle.

Stages 2 to 4 are checked only when stage 0 and 1 hold (nothing can be judged against an itinerary that
is not an option for this trip); after that every constraint is checked, so a failed consistency check
never hides whether the cabin or the itinerary was right. The message names the first failing constraint
in this order and how many more fail. Shape problems (types, Enum values, missing or extra fields) never
get here: NanoAgent's build_output refuses them first.

Scoring (``valid`` is strict: true only when every constraint holds, and then the score is 1.0):

* 0.0 when the answer key is broken, the itinerary is unknown or serves another trip, the fields contradict
  the decision (a "booking" that names no itinerary, or a needs_exception that books something), or the
  decision itself is wrong. These answers carry nothing a travel desk could use, so an empty, lazy or
  other-scenario answer scores 0.
* Otherwise the sum of the credit for each part of the booking that equals the oracle's: itinerary 0.40,
  cabin 0.20, reimbursable amount 0.20, required documents 0.10, disallowed items 0.10 (each list as a
  set, all or nothing). A part also has to be internally consistent to earn its credit: a cabin the
  itinerary does not sell, an amount outside (0, fare] or a repeated list entry forfeits that part.
  Being wrong in either direction (a cent over or under, a cabin too high or too low) earns the same 0.

The score is 1.0 exactly when the booking is valid: an itinerary from an unlisted airport or a
non-complying one under Fly America is never the oracle's, so it forfeits the itinerary credit.
"""

from .checks import UNEXPECTED, fixtures, plain, result
from .rules import (
    LISTED_AIRPORTS,
    MEETING_WINDOW,
    fly_america_applies,
    fly_america_ok,
    is_international,
    oracle,
    ranking,
)
from .world import days_between, itinerary_segments, search, utc_minutes

TEXT = {
    "reference-matches-oracle": "The pinned answer key equals the verifier's own oracle",
    "itinerary-exists": "The itinerary id names an itinerary in the inventory",
    "itinerary-serves-request": "The itinerary leaves on the departure date and lands at the destination",
    "fields-match-decision": "book names an itinerary and a cabin; needs_exception names none, 0 cents, empty lists",
    "cabin-is-sold": "The itinerary sells a fare in the booked cabin",
    "amount-within-fare": "The reimbursable amount is positive and at most the booked fare",
    "documents-unique": "No document is listed twice",
    "disallowed-unique": "No disallowed item is listed twice",
    "decision-correct": "book or needs_exception follows the 90-day booking window (C9)",
    "departs-listed-airport": "The itinerary leaves one of the seven listed airports (C5)",
    "fly-america-compliant": "Under Fly America, a complying itinerary is booked when one exists (C8)",
    "cabin-correct": "The cabin is the one C1-C7 give",
    "itinerary-correct": "The itinerary is the one C7 ranks first",
    "amount-correct": "The reimbursable amount follows C12",
    "documents-correct": "The required documents are exactly those C8 and C10 give",
    "disallowed-correct": "The disallowed items are exactly those C11 gives",
}
# Partial credit, in hundredths, for each part of the booking that equals the oracle's ...
CREDIT = {"itinerary-correct": 40, "cabin-correct": 20, "amount-correct": 20, "documents-correct": 10, "disallowed-correct": 10}
# ... provided the part is internally consistent too.
CONSISTENT = {
    "cabin-correct": "cabin-is-sold",
    "amount-correct": "amount-within-fare",
    "documents-correct": "documents-unique",
    "disallowed-correct": "disallowed-unique",
}
# Constraints whose failure leaves nothing to credit; the stage-1 ones also block every later check.
FATAL = ("reference-matches-oracle", "itinerary-exists", "itinerary-serves-request", "fields-match-decision", "decision-correct")
BLOCKING_STAGES = 2  # stages 0 and 1: the answer key and referential integrity


def verify_input(value):
    return result(True, "input is valid")  # a scenario Enum member is all the input there is


def verify_output(input_value, output_value, workspace):
    try:
        world, scenario = fixtures(plain(input_value)["scenario"])
        key = oracle(world, scenario)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")
    if plain(output_value) != key:
        return result(False, "compute_compliant_booking differs from the verifier's oracle", expected=key)
    return result(True, "the answer key matches the verifier's oracle")


def verify_task(arguments, output, reference, workspace):
    try:
        world, scenario = fixtures(plain(arguments)["scenario"])
        key = oracle(world, scenario)
        pinned = None if reference is None else plain(reference)
        return judge(world, scenario, key, pinned, plain(output))
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")


def judge(world, scenario, key, pinned, given):
    stages = [
        [("reference-matches-oracle", lambda: reference_problem(key, pinned))],
        [
            ("itinerary-exists", lambda: exists_problem(world, given)),
            ("itinerary-serves-request", lambda: serves_problem(world, scenario, given)),
        ],
        [
            ("fields-match-decision", lambda: fields_problem(given)),
            ("cabin-is-sold", lambda: sold_problem(world, given)),
            ("amount-within-fare", lambda: amount_range_problem(world, given)),
            ("documents-unique", lambda: unique_problem(given["required_documents"])),
            ("disallowed-unique", lambda: unique_problem(given["disallowed_items"])),
        ],
        [
            ("decision-correct", lambda: decision_problem(scenario, key, given)),
            ("departs-listed-airport", lambda: airport_problem(world, given)),
            ("fly-america-compliant", lambda: fly_america_problem(world, scenario, given)),
            ("cabin-correct", lambda: cabin_problem(world, scenario, key, given)),
            ("itinerary-correct", lambda: itinerary_problem(world, scenario, key, given)),
            ("amount-correct", lambda: amount_problem(scenario, key, given)),
        ],
        [
            ("documents-correct", lambda: set_problem(key["required_documents"], given["required_documents"])),
            ("disallowed-correct", lambda: set_problem(key["disallowed_items"], given["disallowed_items"])),
        ],
    ]
    constraints, blocked = [], None
    for number, stage in enumerate(stages):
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
        if failed and blocked is None and number < BLOCKING_STAGES:
            blocked = failed[0]["id"]
    failed = [item for item in constraints if item["ok"] is False]
    credit = score_credit(constraints)
    score = sum(credit.values()) / 100
    if not failed:
        return result(True, f"the booking complies: {summary(given)}", constraints=constraints, expected=key, credit=credit)
    more = f" (+{len(failed) - 1} more)" if len(failed) > 1 else ""
    return result(
        False, f"{failed[0]['id']}: {failed[0]['message']}{more}", score=score, constraints=constraints, expected=key, credit=credit
    )


def score_credit(constraints):
    """The hundredths each creditable constraint earns: its weight when it and its consistency check hold,
    0 otherwise, and 0 for all when a fatal constraint failed or was never reached."""
    states = {item["id"]: item["ok"] for item in constraints}
    if any(states[identifier] is not True for identifier in FATAL):
        return {identifier: 0 for identifier in CREDIT}
    return {
        identifier: weight if states[identifier] is True and states.get(CONSISTENT.get(identifier), True) is True else 0
        for identifier, weight in CREDIT.items()
    }


def entry(identifier, ok, expected, actual, message):
    return {"id": identifier, "constraint": TEXT[identifier], "ok": ok, "expected": expected, "actual": actual, "message": message}


def summary(booking):
    if booking["decision"] == "needs_exception":
        return "needs_exception, nothing booked"
    return f"book {booking['itinerary_id']} in {booking['cabin']}, {booking['reimbursable_amount_cents']} cents reimbursable"


def reference_problem(key, pinned):
    if pinned is not None and pinned != key:
        return key, pinned, "the pinned answer key differs from the verifier's oracle, so the plugin itself is broken"
    return None


def exists_problem(world, given):
    itinerary_id = given["itinerary_id"]
    if itinerary_id is not None and itinerary_id not in world["itineraries"]:
        return None, itinerary_id, f"itinerary {itinerary_id!r} is not in the inventory"
    return None


def serves_problem(world, scenario, given):
    if given["itinerary_id"] not in world["itineraries"]:
        return None  # nothing booked, or itinerary-exists already fails
    segments = itinerary_segments(world, world["itineraries"][given["itinerary_id"]])
    wanted = (scenario["departure_date"], scenario["destination"])
    actual = (segments[0]["depart_local"][:10], segments[-1]["destination"])
    if actual != wanted:
        return list(wanted), list(actual), (
            f"itinerary {given['itinerary_id']} leaves on {actual[0]} for {actual[1]}, "
            f"but the trip leaves on {wanted[0]} for {wanted[1]}"
        )
    return None


def fields_problem(given):
    if given["decision"] == "book":
        if given["itinerary_id"] is None or given["cabin"] is None:
            return None, None, "decision book must name both an itinerary and a cabin"
        return None
    unbooked = (given["itinerary_id"], given["cabin"], given["reimbursable_amount_cents"], given["required_documents"], given["disallowed_items"])
    if unbooked != (None, None, 0, [], []):
        return None, None, "decision needs_exception books nothing: itinerary_id and cabin null, 0 cents, both lists empty"
    return None


def booked_fare(world, given):
    """The fare of the booked itinerary and cabin; None when nothing is booked or that cabin is not sold."""
    if given["decision"] != "book" or given["itinerary_id"] is None or given["cabin"] is None:
        return None
    return world["itineraries"][given["itinerary_id"]]["fares_cents"][given["cabin"]]


def sold_problem(world, given):
    booked = given["decision"] == "book" and None not in (given["itinerary_id"], given["cabin"])
    if booked and booked_fare(world, given) is None:
        return None, given["cabin"], f"itinerary {given['itinerary_id']} sells no {given['cabin']} fare"
    return None


def amount_range_problem(world, given):
    fare, amount = booked_fare(world, given), given["reimbursable_amount_cents"]
    if fare is not None and not 0 < amount <= fare:
        return fare, amount, f"{amount} cents is not between 1 and the booked fare, {fare} cents"
    return None


def unique_problem(items):
    repeated = sorted({item for item in items if items.count(item) > 1})
    if repeated:
        return None, repeated, f"listed more than once: {', '.join(repeated)}"
    return None


def decision_problem(scenario, key, given):
    if given["decision"] == key["decision"]:
        return None
    days = days_between(scenario["booking_date"], scenario["departure_date"])
    side = "more than 90, so the ticket may not be bought yet" if key["decision"] == "needs_exception" else "within 90, so book"
    return key["decision"], given["decision"], f"departure is {days} days after the booking date: {side}"


def airport_problem(world, given):
    if given["itinerary_id"] is None:
        return None
    origin = itinerary_segments(world, world["itineraries"][given["itinerary_id"]])[0]["origin"]
    if origin not in LISTED_AIRPORTS:
        return list(LISTED_AIRPORTS), origin, f"itinerary {given['itinerary_id']} leaves {origin}, which is not one of the seven listed airports"
    return None


def fly_america_problem(world, scenario, given):
    if given["itinerary_id"] is None or not fly_america_applies(world, scenario):
        return None
    itinerary = world["itineraries"][given["itinerary_id"]]
    if fly_america_ok(world, itinerary):
        return None
    candidates = search(world, LISTED_AIRPORTS, scenario["destination"], scenario["departure_date"])
    complying = sorted(item["itinerary_id"] for item in candidates if fly_america_ok(world, item))
    if not complying:
        return None
    foreign = next(
        segment["flight"]
        for segment in itinerary_segments(world, itinerary)
        if not world["carriers"][segment["marketing_carrier"]]["us_flag_carrier"]
    )
    return complying, given["itinerary_id"], (
        f"{foreign} on itinerary {given['itinerary_id']} is sold under a foreign carrier's flight number, "
        f"and complying itineraries exist: {', '.join(complying)}"
    )


def entitlement_facts(world, scenario, itinerary_id):
    """Why an itinerary allows the cabin it does, in words."""
    if not is_international(world, scenario):
        return "the trip is domestic, so economy"
    segments = itinerary_segments(world, world["itineraries"][itinerary_id])
    longest = max(segment["in_air_minutes"] for segment in segments)
    text = f"{itinerary_id}'s longest single flight is {longest} in-air minutes"
    if scenario["meeting_start_utc"] is None:
        return text + " and there is no meeting"
    gap = utc_minutes(scenario["meeting_start_utc"]) - utc_minutes(segments[-1]["arrive_utc"])
    return text + f" and the meeting starts {gap} minutes after landing (window 0 to {MEETING_WINDOW})"


def cabin_problem(world, scenario, key, given):
    if given["cabin"] == key["cabin"]:
        return None
    if key["cabin"] is None:
        return None, given["cabin"], "nothing may be booked"
    why = entitlement_facts(world, scenario, key["itinerary_id"])
    return key["cabin"], given["cabin"], f"cabin {given['cabin']} instead of {key['cabin']}: {why}; requested {scenario['requested_cabin']}"


def itinerary_problem(world, scenario, key, given):
    if given["itinerary_id"] == key["itinerary_id"]:
        return None
    if key["itinerary_id"] is None:
        return None, given["itinerary_id"], "nothing may be booked"
    best = ranking(world, scenario)[0]
    return key["itinerary_id"], given["itinerary_id"], (
        f"itinerary {given['itinerary_id']} instead of {key['itinerary_id']}: C7 ranks {key['itinerary_id']} first "
        f"({best['cabin']}, {best['fare_cents']} cents)"
    )


def amount_problem(scenario, key, given):
    if given["reimbursable_amount_cents"] == key["reimbursable_amount_cents"]:
        return None
    why = (
        f"the lower of the fare and the business-only comparison fare, {scenario['business_only_fare_cents']} cents"
        if scenario["personal_days"] > 0
        else "the booked fare"
    )
    return key["reimbursable_amount_cents"], given["reimbursable_amount_cents"], (
        f"{given['reimbursable_amount_cents']} cents instead of {key['reimbursable_amount_cents']}: the amount is {why}"
    )


def set_problem(wanted, given):
    missing = sorted(set(wanted) - set(given))
    extra = sorted(set(given) - set(wanted))
    if not missing and not extra:
        return None
    parts = ([f"missing {', '.join(missing)}"] if missing else []) + ([f"not required {', '.join(extra)}"] if extra else [])
    return sorted(wanted), sorted(given), "; ".join(parts)
