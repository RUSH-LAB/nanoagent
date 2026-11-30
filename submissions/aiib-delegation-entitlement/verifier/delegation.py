"""The entitle-aiib-delegation verdict, and the checks of its reference tool compute_delegation_entitlements.

The verifier computes every traveler's correct entry itself (rules.oracle over the bundled fixtures) and
checks the submitted list against it in stages, each a list of constraints with stable ids (the reason codes):

1. answer key: the pinned reference equals the verifier's own oracle (else the plugin is broken);
2. referential integrity: exactly the delegation's travelers, each once, and approver ids that exist;
3. internal consistency: each entry's upgrade fields and cost differential agree with its own entitled
   cabin, and no one approves their own trip;
4. policy decision against the oracle: entitled cabin (s. 5.2), funding of upgrades (s. 5.2.1, 3.7) and the
   cost differential (C11);
5. approvals against the oracle: the Travel Approving Authority (s. 4.1.1-4.1.2) and the Budget Holder
   (s. 4.1.6).

A stage is checked only when every earlier stage holds. The message names the first failing constraint,
its first failing traveler with the rule and the numbers involved, and how many more fail. Shape problems
(types, Enum values, missing or extra fields) never get here: NanoAgent's build_output refuses them first.

Score (partial credit, never gameable): the number of delegation members whose entry equals the oracle's
exactly, divided by the larger of the delegation's size and the number of distinct traveler ids submitted.
A member listed more than once earns nothing (the submission does not say which copy is meant), a member
left out earns nothing, an unknown or other-scenario traveler enlarges the denominator, and an unknown
approver id simply makes that one entry wrong. So a perfect answer with one typo'd approver id or one
dropped traveler scores (n - 1) / n, not 0; an empty, lazy or other-scenario answer scores 0.0 because no
entry is exactly right; and being wrong in either direction (economy for business, business for economy,
too high or too low a differential) costs the same, the whole entry. Stage 1 failing means the plugin's own
answer key disagrees with its oracle: that is a plugin fault, scored 0.0. The verdict is valid only when
every constraint holds, which is exactly when the score is 1.0.
"""

from collections import Counter

from .checks import UNEXPECTED, fixtures, plain, result
from .rules import (
    BUSINESS_FROM,
    LADDER,
    approver_basis,
    budget_holder_approver,
    cumulative_in_air,
    fare_cents,
    oracle,
    president_id,
)
from .world import itinerary_segments

TEXT = {
    "reference-matches-oracle": "The pinned answer key equals the verifier's own oracle",
    "travelers-known": "Every traveler_id is a member of this delegation",
    "travelers-unique": "No traveler is listed twice",
    "travelers-complete": "Every member of the delegation is listed",
    "approver-ids-known": "Every approver id names a person in the org chart",
    "upgrade-levels-match-cabins": "upgrade_levels is the ladder distance from the entry's entitled cabin to the request (C5)",
    "allowed-matches-levels": "requested_cabin_allowed is true exactly when upgrade_levels is 0 (C5)",
    "upgrade-approver-matches-levels": "upgrade_approver_role is set exactly when upgrade_levels is above 0 (s. 5.2.8, C6)",
    "differential-matches-levels": "cost_differential_cents is set, and above 0, exactly when upgrade_levels is above 0 (C11)",
    "no-self-approval": "No traveler is their own approver",
    "entitled-cabin-correct": "The entitled cabin is the one s. 5.2 and C1-C3 give",
    "funding-correct": "The funding restriction is the one C6 gives",
    "differential-correct": "The cost differential is the requested cabin's fare minus the entitled cabin's (C11)",
    "pre-trip-approver-correct": "The Travel Approving Authority is the one s. 4.1 and C7 give",
    "budget-holder-correct": "The Budget Holder approver is the one s. 4.1.6 and C8 give",
}


def verify_input(value):
    return result(True, "input is valid")  # a scenario Enum member is all the input there is


def verify_output(input_value, output_value, workspace):
    try:
        world, scenario = fixtures(plain(input_value)["scenario"])
        key = oracle(world, scenario)
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")
    if plain(output_value) != key:
        return result(False, "compute_delegation_entitlements differs from the verifier's oracle", expected=key)
    return result(True, "the answer key matches the verifier's oracle")


def verify_task(arguments, output, reference, workspace):
    try:
        world, scenario = fixtures(plain(arguments)["scenario"])
        key = oracle(world, scenario)
        pinned = None if reference is None else plain(reference)
        return judge(world, scenario, key, pinned, plain(output)["travelers"])
    except UNEXPECTED as error:
        return result(False, f"verifier-error: {error!r}")


def judge(world, scenario, key, pinned, given):
    members = {member["traveler_id"]: member for member in scenario["travelers"]}
    wanted = {entry["traveler_id"]: entry for entry in key["travelers"]}
    by_id = {entry["traveler_id"]: entry for entry in given}
    facts = (world, scenario, members, wanted, by_id)
    stages = [
        [("reference-matches-oracle", lambda: reference_problem(key, pinned))],
        [
            ("travelers-known", lambda: known_problem(members, given)),
            ("travelers-unique", lambda: unique_problem(given)),
            ("travelers-complete", lambda: complete_problem(members, given)),
            ("approver-ids-known", lambda: approver_ids_problem(world, given)),
        ],
        [
            ("upgrade-levels-match-cabins", lambda: per_traveler(facts, levels_problem)),
            ("allowed-matches-levels", lambda: per_traveler(facts, allowed_problem)),
            ("upgrade-approver-matches-levels", lambda: per_traveler(facts, role_problem)),
            ("differential-matches-levels", lambda: per_traveler(facts, differential_shape_problem)),
            ("no-self-approval", lambda: per_traveler(facts, self_problem)),
        ],
        [
            ("entitled-cabin-correct", lambda: per_traveler(facts, cabin_problem)),
            ("funding-correct", lambda: per_traveler(facts, funding_problem)),
            ("differential-correct", lambda: per_traveler(facts, differential_problem)),
        ],
        [
            ("pre-trip-approver-correct", lambda: per_traveler(facts, approver_problem)),
            ("budget-holder-correct", lambda: per_traveler(facts, budget_problem)),
        ],
    ]
    constraints, blocked = [], None
    for stage in stages:
        for identifier, check in stage:
            if blocked is not None:
                constraints.append(entry(identifier, None, None, None, f"not checked: {blocked} failed"))
                continue
            problem = check()
            constraints.append(entry(identifier, True, None, None, "") if problem is None else entry(identifier, False, *problem))
        failed = [item for item in constraints if item["ok"] is False]
        if failed and blocked is None:
            blocked = failed[0]["id"]
    failed = [item for item in constraints if item["ok"] is False]
    exact, score = partial_credit(wanted, given)
    if not failed:
        return result(True, f"all {len(wanted)} travelers are right", constraints=constraints, expected=key, exact_travelers=exact)
    if failed[0]["id"] == "reference-matches-oracle":
        score = 0.0  # the plugin's own answer key is wrong: no credit can be computed against it
    more = f" (+{len(failed) - 1} more failing checks)" if len(failed) > 1 else ""
    return result(
        False,
        f"{failed[0]['id']}: {failed[0]['message']}{more}",
        score=score,
        constraints=constraints,
        expected=key,
        exact_travelers=exact,
    )


def partial_credit(wanted, given):
    """(the delegation members listed exactly once whose entry equals the oracle's, sorted; the score): exact
    members over the larger of the delegation's size and the number of distinct ids submitted, so a dropped,
    repeated or foreign traveler costs exactly one share and nothing else earns credit."""
    counts = Counter(item["traveler_id"] for item in given)
    once = {item["traveler_id"]: item for item in given if counts[item["traveler_id"]] == 1}
    exact = sorted(tid for tid, item in wanted.items() if once.get(tid) == item)
    denominator = max(len(wanted), len(counts))
    return exact, (len(exact) / denominator if denominator else 1.0)


def entry(identifier, ok, expected, actual, message):
    return {"id": identifier, "constraint": TEXT[identifier], "ok": ok, "expected": expected, "actual": actual, "message": message}


def per_traveler(facts, check):
    """Run ``check(facts, traveler_id, given_entry)`` for every listed traveler, in the delegation's order;
    None when all hold, else (expected by traveler, actual by traveler, the first message (+N more))."""
    _, _, members, _, by_id = facts
    problems = [(tid, check(facts, tid, by_id[tid])) for tid in members if tid in by_id]
    problems = [(tid, problem) for tid, problem in problems if problem is not None]
    if not problems:
        return None
    expected = {tid: problem[0] for tid, problem in problems}
    actual = {tid: problem[1] for tid, problem in problems}
    more = f" (+{len(problems) - 1} more travelers)" if len(problems) > 1 else ""
    return expected, actual, problems[0][1][2] + more


def reference_problem(key, pinned):
    if pinned is not None and pinned != key:
        return key, pinned, "the pinned answer key differs from the verifier's oracle, so the plugin itself is broken"
    return None


def known_problem(members, given):
    unknown = sorted({item["traveler_id"] for item in given if item["traveler_id"] not in members})
    if unknown:
        return sorted(members), unknown, f"{', '.join(unknown)} not in this delegation, whose travelers are {', '.join(members)}"
    return None


def unique_problem(given):
    counts = Counter(item["traveler_id"] for item in given)
    repeated = sorted(tid for tid, count in counts.items() if count > 1)
    if repeated:
        return None, repeated, f"listed more than once: {', '.join(repeated)}"
    return None


def complete_problem(members, given):
    listed = {item["traveler_id"] for item in given}
    missing = [tid for tid in members if tid not in listed]
    if missing:
        return list(members), sorted(listed), f"missing {', '.join(missing)}: every delegation member needs an entry (C10)"
    return None


def approver_ids_problem(world, given):
    bad = []
    for item in given:
        for field in ("pre_trip_approver_id", "budget_holder_approver_id"):
            if item[field] is not None and item[field] not in world["people"]:
                bad.append(f"{field} {item[field]} of {item['traveler_id']}")
    if bad:
        return None, bad, f"{bad[0]} is not a person in the org chart" + (f" (+{len(bad) - 1} more)" if len(bad) > 1 else "")
    return None


def levels_problem(facts, tid, item):
    requested = facts[2][tid]["requested_cabin"]
    steps = max(0, LADDER.index(requested) - LADDER.index(item["entitled_cabin"]))
    if item["upgrade_levels"] != steps:
        return steps, item["upgrade_levels"], (
            f"{tid} upgrade_levels {item['upgrade_levels']}, but requested {requested} over the entry's own entitled "
            f"{item['entitled_cabin']} is {steps} ladder steps (economy < business < first, floored at 0)"
        )
    return None


def allowed_problem(facts, tid, item):
    should = item["upgrade_levels"] == 0
    if item["requested_cabin_allowed"] != should:
        return should, item["requested_cabin_allowed"], (
            f"{tid} requested_cabin_allowed {item['requested_cabin_allowed']} with upgrade_levels {item['upgrade_levels']}: "
            "it is true exactly when upgrade_levels is 0"
        )
    return None


def role_problem(facts, tid, item):
    should = "TAA_WITH_BU_HEAD" if item["upgrade_levels"] > 0 else None
    if item["upgrade_approver_role"] != should:
        return should, item["upgrade_approver_role"], (
            f"{tid} upgrade_approver_role {item['upgrade_approver_role']} with upgrade_levels {item['upgrade_levels']}: "
            "an upgrade needs TAA_WITH_BU_HEAD (s. 5.2.8), no upgrade needs none"
        )
    return None


def differential_shape_problem(facts, tid, item):
    levels, differential = item["upgrade_levels"], item["cost_differential_cents"]
    if levels > 0 and (differential is None or differential <= 0):
        return "a positive amount", differential, (
            f"{tid} cost_differential_cents {differential} with upgrade_levels {levels}: an upgrade costs the traveler "
            "the positive fare difference (C11)"
        )
    if levels == 0 and differential is not None:
        return None, differential, f"{tid} cost_differential_cents {differential} with upgrade_levels 0: no upgrade, so null (C11)"
    return None


def self_problem(facts, tid, item):
    if tid in (item["pre_trip_approver_id"], item["budget_holder_approver_id"]):
        return None, tid, f"{tid} is named as their own approver"
    return None


def flight_time_words(world, itinerary_id):
    """How the cumulative flight time adds up, in words, e.g. '150 + 90 = 240 min (layover 110 min not counted)'."""
    itinerary = world["itineraries"][itinerary_id]
    legs = [segment["in_air_minutes"] for segment in itinerary_segments(world, itinerary)]
    total = cumulative_in_air(world, itinerary_id)
    text = f"{' + '.join(str(leg) for leg in legs)} = {total} min" if len(legs) > 1 else f"{total} min"
    if itinerary["layover_minutes"]:
        text += f" (layover {', '.join(str(m) for m in itinerary['layover_minutes'])} min not counted)"
    return text


def cabin_problem(facts, tid, item):
    world, _, members, wanted, _ = facts
    expected = wanted[tid]["entitled_cabin"]
    if item["entitled_cabin"] == expected:
        return None
    person, member = world["people"][tid], members[tid]
    if person["senior_role"] != "none":
        why = f"senior_role {person['senior_role']} always flies business, whatever the flight time (s. 5.2.6, C3a)"
    elif member["trip_purpose"] == "training":
        why = (
            f"trip_purpose training: economy whatever the flight time (s. 5.2.2, C3b), even though cumulative in-air is "
            f"{flight_time_words(world, member['itinerary_id'])}"
        )
    else:
        total = cumulative_in_air(world, member["itinerary_id"])
        side = f"is >= {BUSINESS_FROM}, so business" if total >= BUSINESS_FROM else f"is < {BUSINESS_FROM}, so economy"
        why = (
            f"cumulative in-air {flight_time_words(world, member['itinerary_id'])} {side} (s. 5.2.1, C1-C3); "
            f"grade {person['grade']} with senior_role none adds nothing"
        )
    return expected, item["entitled_cabin"], f"{tid} entitled_cabin {item['entitled_cabin']} instead of {expected}: {why}"


def funding_problem(facts, tid, item):
    expected = facts[3][tid]["funding_restriction"]
    if item["funding_restriction"] == expected:
        return None
    levels = facts[3][tid]["upgrade_levels"]
    why = "an upgrade above entitlement is a personal preference the traveler pays for" if levels else "no upgrade, so no restriction"
    return expected, item["funding_restriction"], (
        f"{tid} funding_restriction {item['funding_restriction']} instead of {expected}: upgrade_levels {levels}, {why} "
        "(s. 5.2.1, 3.7, C6)"
    )


def differential_problem(facts, tid, item):
    world, _, members, wanted, _ = facts
    expected = wanted[tid]["cost_differential_cents"]
    if item["cost_differential_cents"] == expected:
        return None
    member = members[tid]
    if expected is None:
        why = f"upgrade_levels {wanted[tid]['upgrade_levels']}, so no upgrade and no differential (C11)"
    else:
        requested, entitled, itinerary_id = member["requested_cabin"], wanted[tid]["entitled_cabin"], member["itinerary_id"]
        why = (
            f"on {itinerary_id} the {requested} fare {fare_cents(world, itinerary_id, requested)} minus the entitled "
            f"{entitled} fare {fare_cents(world, itinerary_id, entitled)} is {expected} cents (C11)"
        )
    return expected, item["cost_differential_cents"], (
        f"{tid} cost_differential_cents {item['cost_differential_cents']} instead of {expected}: {why}"
    )


def approver_problem(facts, tid, item):
    world = facts[0]
    expected = facts[3][tid]["pre_trip_approver_id"]
    if item["pre_trip_approver_id"] == expected:
        return None
    _, basis = approver_basis(world, tid)
    people = world["people"]
    boss = people[people[tid]["reports_to"]]
    if basis == "vice_president":
        why = f"{tid} is a Vice President, so the President {president_id(world)} is the TAA (s. 4.1.1)"
    elif basis == "unit_head_reporting_to_president":
        why = f"{tid} heads {people[tid]['business_unit']} and reports directly to the President {president_id(world)} (s. 4.1.1)"
    elif basis == "direct_supervisor":
        why = f"{tid} reports to {boss['person_id']} ({boss['grade']}, Manager grade or above) (s. 4.1.2, C7)"
    else:
        taa = people[expected]
        why = (
            f"{tid} reports to {boss['person_id']} ({boss['grade']}, below Manager grade), so walk up reports_to to "
            f"{expected} ({taa['grade']}) (s. 4.1.2, C7)"
        )
    return expected, item["pre_trip_approver_id"], f"{tid} pre_trip_approver_id {item['pre_trip_approver_id']} instead of {expected}: {why}"


def budget_problem(facts, tid, item):
    world, scenario = facts[0], facts[1]
    expected = budget_holder_approver(world, scenario, tid)
    if item["budget_holder_approver_id"] == expected:
        return None
    unit, planning = world["people"][tid]["business_unit"], scenario["planning_unit"]
    if expected is None:
        why = f"{tid} belongs to the planning unit {planning}, so no Budget Holder approval (C8)"
    else:
        why = f"{tid} belongs to {unit}, not the planning unit {planning}, so {planning}'s Budget Holder {expected} approves too (s. 4.1.6, C8)"
    return expected, item["budget_holder_approver_id"], (
        f"{tid} budget_holder_approver_id {item['budget_holder_approver_id']} instead of {expected}: {why}"
    )
