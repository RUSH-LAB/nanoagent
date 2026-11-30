"""The verifier against hand-written submissions (no agent): the brief's section 7 matrix. Correct,
incorrect, missing, consistency and verifier-caught malformed cases run through verify_task; shape
problems are refused by build_output before any verifier runs, exactly as in NanoAgent."""

import json

import pytest
from helpers import SCENARIOS, TASK, arguments, case, reference, verdict
from slimconfig import build_output

import verifier
from contract import CityPairInput, FtrBookingOutput

ORDER = [
    "reference-matches-oracle",
    "carrier-known",
    "fields-match-decision",
    "fare-matches-award",
    "cabin-within-ceiling",
    "mie-in-range",
    "decision-correct",
    "cabin-ceiling-correct",
    "award-in-effect",
    "fare-type-correct",
    "fare-correct",
    "mie-correct",
]
GOLD_CHICAGO = case("chicago-review")["expected"]
GOLD_CATANIA = case("catania-port-visit")["expected"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_hand_written_answer_passes(scenario: str) -> None:
    result = verdict(scenario, case(scenario)["expected"])
    assert result["valid"] is True and result["score"] == 1.0, result["message"]
    assert [entry["id"] for entry in result["details"]["constraints"]] == ORDER
    assert all(entry["ok"] is True for entry in result["details"]["constraints"])


@pytest.mark.parametrize(
    ("scenario", "index"), [(scenario, index) for scenario in SCENARIOS for index in range(len(case(scenario)["broken"]))]
)
def test_each_broken_answer_fails_with_its_reason_code(scenario: str, index: int) -> None:
    broken = case(scenario)["broken"][index]
    result = verdict(scenario, {**case(scenario)["expected"], **broken["change"]})
    assert result["valid"] is False and 0.0 <= result["score"] < 1.0  # tests/test_score.py pins the partial credit
    assert result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])
    failing = [entry for entry in result["details"]["constraints"] if entry["ok"] is False]
    assert failing[0]["id"] == broken["reason"]


def test_a_failed_stage_leaves_later_stages_unchecked() -> None:
    result = verdict("chicago-review", {**GOLD_CHICAGO, "carrier": "ZZ"})
    states = {entry["id"]: entry["ok"] for entry in result["details"]["constraints"]}
    assert states["carrier-known"] is False
    assert all(states[identifier] is None for identifier in ORDER[2:])


def test_a_message_counts_the_other_failures() -> None:
    # Expired UA _CA with an economy ceiling and no step-down: ceiling, award, and fare all wrong.
    result = verdict("catania-port-visit", {**GOLD_CATANIA, "carrier": "UA", "fare_cents": 55500, "max_authorizable_cabin": "economy"})
    assert result["message"].startswith("cabin-ceiling-correct: ceiling economy instead of premium_economy")
    assert result["message"].endswith("(+2 more)")


def test_messages_name_the_rule_and_the_numbers() -> None:
    london = case("london-briefing")["expected"]
    message = verdict("london-briefing", {**london, "fare_type": "_CP", "fare_cents": 190000, "max_authorizable_cabin": "premium_economy"})["message"]
    assert "480 min" in message and "not > 480" in message
    catania = verdict("catania-port-visit", {**GOLD_CATANIA, "carrier": "UA", "fare_cents": 55500})["message"]
    assert "2026-10-01 to 2026-10-20" in catania and "2026-11-10" in catania
    short = verdict("boulder-calibration-check", {**case("boulder-calibration-check")["expected"], "mie_total_cents": 6000})["message"]
    assert "720 min is not more than 720" in short
    government = case("denver-survey-meeting")
    public = verdict("denver-survey-meeting", {**government["expected"], **government["broken"][0]["change"]})["message"]
    assert "restricted_to_government true" in public and "11700" in public


def test_a_wrong_answer_key_is_caught_before_the_submission() -> None:
    wrong_key = build_output({**GOLD_CHICAGO, "fare_cents": 10800}, FtrBookingOutput)
    result = verifier.verify_task(TASK, arguments("chicago-review"), build_output(GOLD_CHICAGO, FtrBookingOutput), wrong_key, ".")
    assert result["valid"] is False and result["message"].startswith("reference-matches-oracle")


def test_without_a_pinned_reference_the_oracle_still_decides() -> None:
    assert verdict("chicago-review", GOLD_CHICAGO, pinned=False)["valid"] is True
    assert verdict("chicago-review", {**GOLD_CHICAGO, "mie_total_cents": 0}, pinned=False)["valid"] is False


@pytest.mark.parametrize(
    ("scenario", "change", "reason"),
    [
        ("chicago-review", {"carrier": None}, "fields-match-decision"),  # missing: a fare decision without a carrier
        ("chicago-review", {"max_authorizable_cabin": None}, "fields-match-decision"),
        ("chicago-review", {"fare_type": "non_contract"}, "carrier-known"),  # no public offer on this trip
        ("chicago-review", {"decision": "use_non_contract_fare"}, "fields-match-decision"),
        # a non-contract fare with no carrier on a trip with no offer: a reason code, never a verifier-error
        ("chicago-review", {"decision": "use_non_contract_fare", "carrier": None, "fare_type": "non_contract"}, "fields-match-decision"),
        ("chicago-review", {"decision": "not_eligible", "carrier": None, "fare_type": "non_contract", "fare_cents": 0, "max_authorizable_cabin": None, "mie_total_cents": None}, "fields-match-decision"),
        ("chicago-review", {"mie_total_cents": -1}, "mie-in-range"),
        ("chicago-review", {"mie_total_cents": 27601}, "mie-in-range"),  # one cent over rate x days
        ("chicago-review", {"mie_total_cents": 27600}, "mie-correct"),  # boundary: in range, but wrong
        ("chicago-review", {"mie_total_cents": None}, "mie-correct"),  # missing M&IE where a rate exists
        ("chicago-review", {"fare_cents": 11201}, "fare-matches-award"),  # one cent off the real fare
        ("tokyo-negotiation", {"fare_type": "_CP", "fare_cents": 0}, "fare-matches-award"),  # TYO-WAS has no _CP
        ("boston-climate-meeting", {"max_authorizable_cabin": "economy"}, "fields-match-decision"),
        ("denver-water-workshop", {"decision": "use_contract_fare"}, "fields-match-decision"),
        ("frankfurt-consultation", {"mie_total_cents": 0}, "mie-in-range"),
    ],
)
def test_incorrect_missing_and_inconsistent_answers(scenario: str, change: dict, reason: str) -> None:
    result = verdict(scenario, {**case(scenario)["expected"], **change})
    assert result["valid"] is False and result["message"].split(":")[0] == reason, result["message"]


@pytest.mark.parametrize(
    "raw",
    [
        {**GOLD_CHICAGO, "fare_cents": "11200"},  # fare as a string
        {**GOLD_CHICAGO, "fare_cents": 11200.0},  # a float for int cents
        {**GOLD_CHICAGO, "fare_cents": True},
        {**GOLD_CHICAGO, "fare_type": "CA"},  # the member name, not the value _CA
        {**GOLD_CHICAGO, "fare_type": "yca"},  # wrong case
        {**GOLD_CHICAGO, "max_authorizable_cabin": "first"},  # first is never authorizable here
        {**GOLD_CHICAGO, "decision": "book"},  # unknown Enum value
        {**GOLD_CHICAGO, "mie_total_cents": 230.0},
        {key: value for key, value in GOLD_CHICAGO.items() if key != "fare_type"},  # missing field
        {key: value for key, value in GOLD_CHICAGO.items() if key != "mie_total_cents"},  # nullable still required
        {**GOLD_CHICAGO, "route_key": "DCA-ORD"},  # extra field
        {**GOLD_CHICAGO, "decision": None},  # null for a non-optional field
        {**GOLD_CHICAGO, "fare_cents": None},
        ["use_contract_fare", "UA"],  # not an object
    ],
)
def test_malformed_outputs_are_refused_before_the_verifier(raw) -> None:
    with pytest.raises(ValueError):
        build_output(raw, FtrBookingOutput)


def test_non_json_output_never_parses() -> None:
    with pytest.raises(json.JSONDecodeError):
        json.loads("{decision: use_contract_fare, carrier: UA}")


@pytest.mark.parametrize(
    ("arguments_value", "output_value"),
    [(None, None), ("nonsense", 7), (arguments("chicago-review"), None), (arguments("chicago-review"), {"decision": "x"})],
)
def test_the_verifier_never_raises(arguments_value, output_value) -> None:
    result = verifier.verify_task(TASK, arguments_value, output_value, None, ".")
    assert result["valid"] is False and result["message"].startswith("verifier-error")


def test_an_unknown_task_or_tool_id_is_a_failed_verdict_not_an_exception() -> None:
    gold = build_output(GOLD_CHICAGO, FtrBookingOutput)
    for result in (
        verifier.verify_task("book-fare", arguments("chicago-review"), gold, None, "."),
        verifier.verify_input("lookup", arguments("chicago-review")),
        verifier.verify_output("lookup", None, None, "."),
    ):
        assert result["valid"] is False and result["message"].startswith("verifier-error")


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_verdicts_are_deterministic_plain_json(scenario: str) -> None:
    broken = {**case(scenario)["expected"], **case(scenario)["broken"][0]["change"]}
    for output in (case(scenario)["expected"], broken):
        first, second = verdict(scenario, output), verdict(scenario, output)
        assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)  # no default=: plain JSON only
        assert isinstance(first["score"], float) and 0.0 <= first["score"] <= 1.0


@pytest.mark.parametrize(
    ("raw", "valid"),
    [
        ({"origin": "ORD", "destination": "DCA"}, True),
        ({"origin": "WAS", "destination": "LON"}, True),
        ({"origin": "ORD", "destination": "ORD"}, False),
        ({"origin": "ord", "destination": "DCA"}, False),
        ({"origin": "KORD", "destination": "DCA"}, False),
    ],
)
def test_lookup_input_checks(raw: dict, valid: bool) -> None:
    assert verifier.verify_input("lookup_city_pair", build_output(raw, CityPairInput))["valid"] is valid


def test_the_reference_tool_output_is_checked_against_the_oracle() -> None:
    good = verifier.verify_output("compute_federal_booking", arguments("tokyo-negotiation"), reference("tokyo-negotiation"), ".")
    bad = verifier.verify_output("compute_federal_booking", arguments("tokyo-negotiation"), reference("london-briefing"), ".")
    assert good["valid"] is True and bad["valid"] is False


def lattice(scenario):
    """Every submission built from the values the trip makes plausible: each decision, every carrier on the
    route plus the offer's and an unknown one, every fare type, every fare any award or the offer sells (and
    0 and one cent off), every cabin, and the M&IE values a wrong reading of C9 could give."""
    import itertools

    from verifier.checks import fixtures
    from verifier.rules import lookup_codes, oracle
    from verifier.world import awards

    world, facts = fixtures(scenario)
    key = oracle(world, facts)
    found = awards(world, *lookup_codes(world, facts))
    offer = facts["public_fare_offer"]
    carriers = sorted({award["airline"] for award in found}) + ["SG" if offer is None else offer["carrier"], "ZZ", None]
    fares = {award[column] for award in found for column in ("yca_fare_cents", "ca_fare_cents", "cp_fare_cents", "business_fare_cents")}
    fares = sorted((fares - {None}) | {0, key["fare_cents"] + 1} | ({offer["fare_cents"]} if offer else set()))
    rate, days = world["per_diem"][facts["per_diem"]["location_id"]]["meals_usd"], facts["per_diem"]["calendar_days"]
    mies = [None, 0, key["mie_total_cents"]] + ([rate * 75 * days, rate * 100 * days] if rate else [])
    for decision, carrier, fare_type, cents, cabin, mie in itertools.product(
        ("use_contract_fare", "use_non_contract_fare", "not_eligible"), carriers, ("_CA", "YCA", "_CP", "_CB", "non_contract", None),
        fares, ("economy", "premium_economy", "business", None), mies
    ):
        yield world, facts, key, {"decision": decision, "carrier": carrier, "fare_type": fare_type, "fare_cents": cents, "max_authorizable_cabin": cabin, "mie_total_cents": mie}


@pytest.mark.parametrize("scenario", ["chicago-review", "catania-port-visit", "denver-water-workshop", "tokyo-negotiation"])
def test_fare_correct_is_a_backstop_that_is_never_the_first_failure(scenario: str) -> None:
    """With exactly one award in effect per trip, carrier-known, fare-matches-award, award-in-effect and
    fare-type-correct already force the oracle's carrier and fare, so fare-correct never fails first. It still
    fails (alongside one of them) whenever the carrier or fare is wrong, and no wrong answer is ever valid."""
    from verifier.booking import judge

    seen_first, seen_secondary, count = set(), 0, 0
    for world, facts, key, given in lattice(scenario):
        count += 1
        result = judge(world, facts, key, None, given)
        assert json.loads(json.dumps(result)) == result  # plain JSON
        if given == key:
            assert result["valid"] is True and result["score"] == 1.0
            continue
        assert result["valid"] is False and 0.0 <= result["score"] < 1.0, (given, result["message"])
        failed = [entry["id"] for entry in result["details"]["constraints"] if entry["ok"] is False]
        seen_first.add(failed[0])
        if "fare-correct" in failed:
            assert failed[0] != "fare-correct" and (given["carrier"], given["fare_cents"]) != (key["carrier"], key["fare_cents"])
            seen_secondary += 1
        elif (given["carrier"], given["fare_cents"]) != (key["carrier"], key["fare_cents"]):
            assert failed[0] in ORDER[:ORDER.index("fare-correct")]  # a wrong fare that fare-correct did not see was blocked earlier
    assert count > 1000 and "fare-correct" not in seen_first and seen_secondary > 0


def test_fare_correct_reports_the_oracle_fare_when_it_is_reached() -> None:
    from verifier.booking import fare_problem

    assert fare_problem(GOLD_CATANIA, GOLD_CATANIA) is None
    expected, actual, message = fare_problem(GOLD_CATANIA, {**GOLD_CATANIA, "carrier": "UA", "fare_cents": 55500})
    assert (expected, actual) == (["DL", 70900], ["UA", 55500]) and message == "UA 55500 cents instead of DL 70900 cents"
    # In a real verdict it fails second: the expired award explains the wrong fare first.
    states = {entry["id"]: entry["ok"] for entry in verdict("catania-port-visit", {**GOLD_CATANIA, "carrier": "UA", "fare_cents": 55500})["details"]["constraints"]}
    assert states["award-in-effect"] is False and states["fare-correct"] is False and states["fare-type-correct"] is True


@pytest.mark.parametrize(
    "change",
    [
        {"extra_field": 1},
        {"decision": "book_it"},
        {"fare_type": "_CX"},
        {"max_authorizable_cabin": "first"},
        {"fare_cents": True},
        {"fare_cents": 112.0},
        {"mie_total_cents": "23000"},
        {"carrier": 7},
    ],
)
def test_a_badly_shaped_output_called_directly_is_a_failed_verdict_not_an_exception(change) -> None:
    # build_output refuses these in a real run; called directly, the verifier refuses them itself.
    output = {**case("chicago-review")["expected"], **change}
    result = verifier.verify_task("book-federal-fare", arguments("chicago-review"), output, reference("chicago-review"), ".")
    assert result["valid"] is False and result["score"] == 0.0
    assert result["message"].startswith("verifier-error: ")


def test_a_missing_field_called_directly_is_a_failed_verdict_not_an_exception() -> None:
    output = dict(case("chicago-review")["expected"])
    del output["mie_total_cents"]
    result = verifier.verify_task("book-federal-fare", arguments("chicago-review"), output, reference("chicago-review"), ".")
    assert result["valid"] is False and result["message"].startswith("verifier-error: the output is not")


def test_the_shape_check_enums_equal_the_contract() -> None:
    from contract import AuthorizedCabin, FareType, FtrDecision
    from verifier.booking import CEILINGS, DECISIONS, FARE_TYPES

    assert DECISIONS == tuple(item.value for item in FtrDecision)
    assert FARE_TYPES == tuple(item.value for item in FareType)
    assert CEILINGS == tuple(item.value for item in AuthorizedCabin)
