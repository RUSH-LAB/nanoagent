"""Partial credit: ``valid`` stays strict, ``score`` says how much of a coherent, eligible answer is right.
Every expected score here is hand-computed from the weights in verifier/booking.py (fare 0.6, with 0.25 for
the right award of the wrong type or the wrong C8 call; ceiling 0.1; M&IE 0.3, null included). Lazy, empty
and other-scenario answers stay at or near 0, and being wrong in either direction scores the same."""

import itertools
import json

import pytest
from helpers import SCENARIOS, case, verdict

NOTHING = {"decision": "not_eligible", "carrier": None, "fare_type": None, "fare_cents": 0, "max_authorizable_cabin": None, "mie_total_cents": None}


def score(scenario, change):
    return verdict(scenario, {**case(scenario)["expected"], **change})["score"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_gold_answer_scores_exactly_one(scenario: str) -> None:
    result = verdict(scenario, case(scenario)["expected"])
    assert result["valid"] is True and result["score"] == 1.0
    assert sum(result["details"]["score_parts"].values()) == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("scenario", "change", "expected"),
    [
        # M&IE wrong, fare and ceiling right: 0.6 + 0.1
        ("chicago-review", {"mie_total_cents": 27600}, 0.7),
        ("chicago-review", {"mie_total_cents": 20700}, 0.7),
        # right award, wrong fare type (YCA instead of _CA): 0.25 + 0.1 + 0.3
        ("atlanta-site-visit", {"fare_type": "YCA", "fare_cents": 40500}, 0.65),
        # C8 missed (the contract fare where the offer applies): 0.25 + 0.1 + 0.3
        ("denver-water-workshop", {"decision": "use_contract_fare", "carrier": "UA", "fare_type": "YCA", "fare_cents": 11700}, 0.65),
        # C8 over-applied (the offer where it does not apply), the same credit the other way
        ("denver-survey-meeting", {"decision": "use_non_contract_fare", "carrier": "SG", "fare_type": "non_contract", "fare_cents": 8900}, 0.65),
        ("denver-basin-briefing", {"decision": "use_non_contract_fare", "carrier": "SG", "fare_type": "non_contract", "fare_cents": 11700}, 0.65),
        ("denver-forecast-exchange", {"decision": "use_non_contract_fare", "carrier": "SG", "fare_type": "non_contract", "fare_cents": 9600}, 0.65),
        # another airport's fare: not a fare of this route, so no fare credit: 0.1 + 0.3
        ("chicago-review", {"fare_cents": 10800}, 0.4),
        # the absent _CA as a $0 fare: same
        ("chicago-review", {"fare_type": "_CA", "fare_cents": 0}, 0.4),
        # the expired UA award: the right ceiling and the right (null, OCONUS) M&IE: 0.1 + 0.3
        ("catania-port-visit", {"carrier": "UA", "fare_cents": 55500}, 0.4),
        # right award, wrong type (YCA instead of _CA): 0.25 + 0.1 + 0.3
        ("catania-port-visit", {"fare_type": "YCA", "fare_cents": 138800}, 0.65),
        # ceiling wrong, fare and M&IE right: 0.6 + 0.3
        ("catania-port-visit", {"max_authorizable_cabin": "economy"}, 0.9),
        # exactly eight hours read as more: wrong ceiling and the _CP of the right award: 0.25 + 0.3
        ("london-briefing", {"fare_type": "_CP", "fare_cents": 190000, "max_authorizable_cabin": "premium_economy"}, 0.55),
        # M&IE priced where none exists (fails mie-in-range): the fare and ceiling still count: 0.6 + 0.1
        ("london-briefing", {"mie_total_cents": 0}, 0.7),
        ("honolulu-reef-survey", {"mie_total_cents": 41400}, 0.7),
        # ceiling understated under a business fare: cabin-within-ceiling fails, so no fare or ceiling credit
        ("tokyo-negotiation", {"max_authorizable_cabin": "premium_economy"}, 0.3),
        # the ineligible traveler booked anyway: the wrong side of C2 earns nothing
        ("boston-modernization-lead", {"decision": "use_contract_fare", "carrier": "AA", "fare_type": "_CA", "fare_cents": 8200, "max_authorizable_cabin": "economy", "mie_total_cents": 13800}, 0.0),
        # not_eligible that still prices M&IE: incoherent
        ("boston-modernization-lead", {"mie_total_cents": 13800}, 0.0),
        # an eligible traveler turned away: the wrong side of C2
        ("boston-records-conference", NOTHING, 0.0),
        # an unknown carrier caps the score at 0 whatever else is right (integrity failure)
        ("chicago-review", {"carrier": "ZZ"}, 0.0),
        # non-contract on a trip with no offer: carrier-known fails
        ("chicago-review", {"decision": "use_non_contract_fare", "fare_type": "non_contract"}, 0.0),
        # M&IE out of range (one cent over rate x days) earns no M&IE credit; the fare and ceiling still count
        ("boulder-sensor-audit", {"mie_total_cents": 8001}, 0.7),
    ],
)
def test_hand_computed_partial_scores(scenario: str, change: dict, expected: float) -> None:
    result = verdict(scenario, {**case(scenario)["expected"], **change})
    assert result["valid"] is False
    assert result["score"] == expected, result["details"]["score_parts"]


@pytest.mark.parametrize(
    ("scenario", "field", "delta"),
    [("chicago-review", "mie_total_cents", 1), ("chicago-review", "mie_total_cents", 100), ("boulder-sensor-audit", "mie_total_cents", 1), ("chicago-review", "fare_cents", 1)],
)
def test_wrong_in_either_direction_scores_the_same(scenario: str, field: str, delta: int) -> None:
    gold = case(scenario)["expected"]
    assert score(scenario, {field: gold[field] + delta}) == score(scenario, {field: gold[field] - delta}) < 1.0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_lazy_and_empty_answers_score_at_or_near_zero(scenario: str) -> None:
    gold = case(scenario)["expected"]
    lazy = [
        {"decision": "use_contract_fare", "carrier": None, "fare_type": None, "fare_cents": 0, "max_authorizable_cabin": None, "mie_total_cents": None},
        {"decision": "use_contract_fare", "carrier": "", "fare_type": "YCA", "fare_cents": 0, "max_authorizable_cabin": "economy", "mie_total_cents": 0},
        {"decision": "use_non_contract_fare", "carrier": "SG", "fare_type": "non_contract", "fare_cents": 0, "max_authorizable_cabin": "economy", "mie_total_cents": 0},
        NOTHING,
    ]
    for answer in lazy:
        if answer == gold:
            continue  # the fixed not_eligible answer is the right one for an ineligible traveler
        result = verdict(scenario, answer)
        assert result["valid"] is False and result["score"] <= 0.1, (answer, result["score"])


def test_other_scenarios_answers_score_low_unless_they_share_the_route() -> None:
    """An answer copied from another scenario on another City Pair earns at most the ceiling (0.1) plus a
    coincidentally shared M&IE total (0.3; several CONUS cities share the $92 rate, and every OCONUS one is null).
    On the same pair it may also earn the right-award partial, and the full fare credit only when the two
    scenarios book the very same fare (twins that differ in M&IE alone); it is never valid."""
    from plugin.fixtures import scenario as load_scenario
    from plugin.fixtures import world
    from plugin.rules import lookup_codes
    from plugin.world import route_key

    routes = {scenario: route_key(*lookup_codes(world(), load_scenario(scenario))) for scenario in SCENARIOS}
    for target, source in itertools.permutations(SCENARIOS, 2):
        copied, gold = case(source)["expected"], case(target)["expected"]
        if copied == gold:
            continue
        result = verdict(target, copied)
        assert result["valid"] is False
        fare = tuple(answer[field] for answer in (copied, gold) for field in ("decision", "carrier", "fare_type", "fare_cents"))
        assert result["details"]["score_parts"]["fare"] < 0.6 or fare[:4] == fare[4:], (target, source)
        if routes[target] != routes[source]:
            shared_mie = 0.3 if copied["mie_total_cents"] == gold["mie_total_cents"] else 0.0
            assert result["score"] <= round(0.1 + shared_mie, 4), (target, source, result["score"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_score_parts_are_plain_json_and_sum_to_the_score(scenario: str) -> None:
    for change in [{}] + [broken["change"] for broken in case(scenario)["broken"]]:
        result = verdict(scenario, {**case(scenario)["expected"], **change})
        parts = result["details"]["score_parts"]
        assert json.loads(json.dumps(parts)) == parts and set(parts) == {"fare", "cabin", "mie"}
        assert result["score"] == round(sum(parts.values()), 4) and 0.0 <= result["score"] <= 1.0
        assert result["valid"] is (result["score"] == 1.0 and not any(entry["ok"] is False for entry in result["details"]["constraints"]))
