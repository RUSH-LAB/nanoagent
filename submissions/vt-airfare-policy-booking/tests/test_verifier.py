"""The verifier against hand-written submissions (no agent). Correct,
incorrect, missing, consistency and verifier-caught malformed cases run through verify_task; shape
problems are refused by build_output before any verifier runs, exactly as in NanoAgent. The partial
score is checked part by part, and shown not to be gameable: empty, lazy, other-scenario and
inconsistent answers earn nothing, and an error in either direction costs the same."""

import json

import pytest
from helpers import SCENARIOS, TASK, arguments, case, itinerary_of, reference, verdict
from slimconfig import build_output

import verifier
from contract import SearchInput, VtBookingOutput

ORDER = [
    "reference-matches-oracle",
    "itinerary-exists",
    "itinerary-serves-request",
    "fields-match-decision",
    "cabin-is-sold",
    "amount-within-fare",
    "documents-unique",
    "disallowed-unique",
    "decision-correct",
    "departs-listed-airport",
    "fly-america-compliant",
    "cabin-correct",
    "itinerary-correct",
    "amount-correct",
    "documents-correct",
    "disallowed-correct",
]
GOLD_SAN_DIEGO = case("san-diego-educator")["expected"]
GOLD_TOKYO = case("tokyo-meeting")["expected"]
WEIGHTS = {"itinerary-correct": 0.4, "cabin-correct": 0.2, "amount-correct": 0.2, "documents-correct": 0.1, "disallowed-correct": 0.1}


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_hand_written_answer_passes(scenario: str) -> None:
    result = verdict(scenario, case(scenario)["expected"])
    assert result["valid"] is True and result["score"] == 1.0, result["message"]
    assert [entry["id"] for entry in result["details"]["constraints"]] == ORDER
    assert all(entry["ok"] is True for entry in result["details"]["constraints"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_list_order_does_not_matter(scenario: str) -> None:
    expected = case(scenario)["expected"]
    flipped = {**expected, "required_documents": expected["required_documents"][::-1], "disallowed_items": expected["disallowed_items"][::-1]}
    assert verdict(scenario, flipped)["valid"] is True


@pytest.mark.parametrize(
    ("scenario", "index"), [(scenario, index) for scenario in SCENARIOS for index in range(len(case(scenario)["broken"]))]
)
def test_each_broken_answer_fails_with_its_reason_code(scenario: str, index: int) -> None:
    broken = case(scenario)["broken"][index]
    result = verdict(scenario, {**case(scenario)["expected"], **broken["change"]})
    assert result["valid"] is False and 0.0 <= result["score"] < 1.0
    assert result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])
    failing = [entry for entry in result["details"]["constraints"] if entry["ok"] is False]
    assert failing[0]["id"] == broken["reason"]
    assert result["score"] == sum(result["details"]["credit"].values()) / 100


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_every_other_scenarios_answer_is_rejected(scenario: str) -> None:
    # The two needs_exception trips (95 and 91 days) share one answer, which is each one's own gold.
    for other in SCENARIOS:
        if case(other)["expected"] != case(scenario)["expected"]:
            result = verdict(scenario, case(other)["expected"])
            assert result["valid"] is False and result["score"] == 0.0, (other, result["message"])


def test_a_failed_integrity_stage_leaves_later_stages_unchecked() -> None:
    result = verdict("austin-conference", {**case("austin-conference")["expected"], "itinerary_id": "I999"})
    states = {entry["id"]: entry["ok"] for entry in result["details"]["constraints"]}
    assert states["itinerary-exists"] is False and result["score"] == 0.0
    assert all(states[identifier] is None for identifier in ORDER[3:])


def test_a_failed_consistency_check_hides_nothing_later() -> None:
    # An amount above the fare on the right flight: the cabin and itinerary checks still run and pass.
    result = verdict("tokyo-meeting", {**GOLD_TOKYO, "reimbursable_amount_cents": GOLD_TOKYO["reimbursable_amount_cents"] + 1})
    states = {entry["id"]: entry["ok"] for entry in result["details"]["constraints"]}
    assert states["amount-within-fare"] is False and states["amount-correct"] is False
    assert states["cabin-correct"] is True and states["itinerary-correct"] is True
    assert result["message"].startswith("amount-within-fare") and result["score"] == 0.8


def test_a_message_counts_the_other_failures() -> None:
    # ATL departure: the airport, the itinerary and the amount are all wrong.
    atl = itinerary_of("DL 2314", "2026-12-03")
    result = verdict("san-diego-educator", {**GOLD_SAN_DIEGO, "itinerary_id": atl, "reimbursable_amount_cents": 39900})
    assert result["message"].startswith(f"departs-listed-airport: itinerary {atl} leaves ATL")
    assert result["message"].endswith("(+2 more)")
    assert result["score"] == 0.4  # cabin, documents and disallowed items were right


@pytest.mark.parametrize(
    ("change", "score"),
    [
        ({"reimbursable_amount_cents": 612399}, 0.8),  # one cent under
        ({"reimbursable_amount_cents": 612401}, 0.8),  # one cent over: the same loss, though it also breaks amount-within-fare
        ({"reimbursable_amount_cents": 1}, 0.8),
        ({"cabin": "premium_economy", "reimbursable_amount_cents": 268900}, 0.6),  # a cabin too low
        ({"cabin": "economy", "reimbursable_amount_cents": 142050}, 0.6),
        ({"cabin": "economy"}, 0.6),  # cabin wrong and the amount no longer fits the fare
        ({"itinerary_id": "I516", "reimbursable_amount_cents": 598000}, 0.4),  # NH in business: right cabin, wrong flight
        ({"itinerary_id": "I255", "reimbursable_amount_cents": 571000}, 0.4),  # the 181-minute connection
        ({"itinerary_id": "I700", "cabin": "premium_economy", "reimbursable_amount_cents": 231500}, 0.2),
        ({"required_documents": ["cost_comparison"]}, 0.9),
        ({"disallowed_items": ["first_class"], "required_documents": ["bag_justification"]}, 0.8),
        ({"required_documents": ["cost_comparison", "cost_comparison"]}, 0.9),  # right set, but repeated: no credit
    ],
)
def test_partial_credit_is_per_part_and_symmetric(change: dict, score: float) -> None:
    result = verdict("tokyo-meeting", {**GOLD_TOKYO, **change})
    assert result["valid"] is False and result["score"] == score, result["message"]
    assert result["score"] == sum(result["details"]["credit"].values()) / 100


@pytest.mark.parametrize(
    ("scenario", "answer"),
    [
        ("tokyo-meeting", {"decision": "book", "itinerary_id": None, "cabin": None, "reimbursable_amount_cents": 0, "required_documents": [], "disallowed_items": []}),
        ("tokyo-meeting", {"decision": "needs_exception", "itinerary_id": None, "cabin": None, "reimbursable_amount_cents": 0, "required_documents": [], "disallowed_items": []}),
        ("tokyo-meeting", {**GOLD_TOKYO, "decision": "needs_exception"}),  # right flight, but the decision contradicts it
        ("tokyo-meeting", {**GOLD_TOKYO, "itinerary_id": "I999"}),
        ("tokyo-meeting", {**GOLD_TOKYO, "itinerary_id": "I846", "reimbursable_amount_cents": 87420}),  # honolulu's flight
        ("london-research-visit", {"decision": "book", "itinerary_id": "I439", "cabin": "economy", "reimbursable_amount_cents": 72500, "required_documents": [], "disallowed_items": []}),
        ("london-research-visit", {**case("london-research-visit")["expected"], "disallowed_items": ["travel_insurance"]}),
        ("lisbon-field-school", case("dublin-manuscript-study")["expected"]),  # 91 days' answer on the 90-day trip
    ],
)
def test_empty_lazy_contradictory_and_other_trip_answers_score_zero(scenario: str, answer: dict) -> None:
    result = verdict(scenario, answer)
    assert result["valid"] is False and result["score"] == 0.0, result["message"]
    assert set(result["details"]["credit"].values()) == {0}


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_score_is_one_exactly_when_the_booking_is_valid(scenario: str) -> None:
    """Over every single-field change of the gold answer to another value seen in any case."""
    expected = case(scenario)["expected"]
    pool = {key: {json.dumps(case(other)["expected"][key]) for other in SCENARIOS} for key in expected}
    pool["reimbursable_amount_cents"] |= {json.dumps(expected["reimbursable_amount_cents"] + delta) for delta in (-1, 1)}
    pool["itinerary_id"] |= {json.dumps(value) for value in ("I999", None)}
    for key, values in pool.items():
        for value in values:
            result = verdict(scenario, {**expected, key: json.loads(value)})
            assert (result["score"] == 1.0) is result["valid"], (key, value, result["message"])
            assert 0.0 <= result["score"] <= 1.0


def test_a_wrong_answer_key_is_caught_before_the_submission() -> None:
    wrong_key = build_output({**case("tokyo-meeting")["expected"], "cabin": "economy"}, VtBookingOutput)
    result = verifier.verify_task(TASK, arguments("tokyo-meeting"), build_output(case("tokyo-meeting")["expected"], VtBookingOutput), wrong_key, ".")
    assert result["valid"] is False and result["message"].startswith("reference-matches-oracle")


def test_without_a_pinned_reference_the_oracle_still_decides() -> None:
    assert verdict("tokyo-meeting", case("tokyo-meeting")["expected"], pinned=False)["valid"] is True
    assert verdict("tokyo-meeting", {**case("tokyo-meeting")["expected"], "cabin": "economy"}, pinned=False)["valid"] is False


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"required_documents": []}, "documents-correct"),  # missing: an empty list where items are required
        ({"disallowed_items": []}, "disallowed-correct"),
        ({"required_documents": ["bag_justification", "cost_comparison", "fly_america_exception_form"]}, "documents-correct"),
        ({"itinerary_id": "I915"}, "itinerary-serves-request"),  # an existing itinerary of another trip (tokyo's UA 803)
        ({"decision": "needs_exception"}, "fields-match-decision"),
        ({"cabin": None}, "fields-match-decision"),
        ({"cabin": "premium_economy"}, "cabin-is-sold"),
        ({"reimbursable_amount_cents": 0}, "amount-within-fare"),
        ({"reimbursable_amount_cents": 46891}, "amount-within-fare"),
        ({"reimbursable_amount_cents": 46890}, "amount-correct"),  # boundary: exactly the fare is consistent, but wrong
        ({"reimbursable_amount_cents": 41229}, "amount-correct"),  # one cent under the comparison fare
    ],
)
def test_incorrect_missing_and_inconsistent_answers(change: dict, reason: str) -> None:
    result = verdict("san-diego-educator", {**GOLD_SAN_DIEGO, **change})
    assert result["valid"] is False and result["message"].split(":")[0] == reason, result["message"]


@pytest.mark.parametrize(
    "raw",
    [
        {**GOLD_SAN_DIEGO, "reimbursable_amount_cents": "41230"},  # fare as a string
        {**GOLD_SAN_DIEGO, "reimbursable_amount_cents": 41230.0},  # a float for int cents
        {**GOLD_SAN_DIEGO, "reimbursable_amount_cents": True},
        {**GOLD_SAN_DIEGO, "cabin": "Economy"},  # wrong case
        {**GOLD_SAN_DIEGO, "cabin": "first"},  # first class is never a bookable cabin
        {**GOLD_SAN_DIEGO, "decision": "approve"},  # unknown Enum value
        {**GOLD_SAN_DIEGO, "required_documents": ["receipt"]},
        {**GOLD_SAN_DIEGO, "disallowed_items": "travel_insurance"},  # a string, not a list
        {key: value for key, value in GOLD_SAN_DIEGO.items() if key != "cabin"},  # missing field
        {key: value for key, value in GOLD_SAN_DIEGO.items() if key != "itinerary_id"},  # nullable still required
        {**GOLD_SAN_DIEGO, "notes": "booked"},  # extra field
        {**GOLD_SAN_DIEGO, "decision": None},  # null for a non-optional field
        ["book", "I363"],  # not an object
    ],
)
def test_malformed_outputs_are_refused_before_the_verifier(raw) -> None:
    with pytest.raises(ValueError):
        build_output(raw, VtBookingOutput)


def test_non_json_output_never_parses() -> None:
    with pytest.raises(json.JSONDecodeError):
        json.loads("{decision: book, itinerary_id: I363}")


@pytest.mark.parametrize(
    ("arguments_value", "output_value"),
    [(None, None), ("nonsense", 7), (arguments("tokyo-meeting"), None), (arguments("tokyo-meeting"), {"decision": "book"})],
)
def test_the_verifier_never_raises(arguments_value, output_value) -> None:
    result = verifier.verify_task(TASK, arguments_value, output_value, None, ".")
    assert result["valid"] is False and result["message"].startswith("verifier-error")


def test_a_reference_that_is_no_contract_instance_still_gives_plain_json() -> None:
    # NanoAgent always pins the reference tool's output; anything else must still yield a JSON verdict, not a raise.
    gold = build_output(GOLD_SAN_DIEGO, VtBookingOutput)
    for pinned in (object(), {1, 2}, "nonsense"):
        result = verifier.verify_task(TASK, arguments("san-diego-educator"), gold, pinned, ".")
        json.dumps(result)
        assert result["valid"] is False


def test_an_unknown_task_or_tool_id_is_a_failed_verdict_not_an_exception() -> None:
    gold = build_output(GOLD_SAN_DIEGO, VtBookingOutput)
    for result in (
        verifier.verify_task("book-trip", arguments("san-diego-educator"), gold, None, "."),
        verifier.verify_input("search", arguments("san-diego-educator")),
        verifier.verify_output("search", None, None, "."),
    ):
        assert result["valid"] is False and result["message"].startswith("verifier-error")


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_verdicts_are_deterministic_plain_json(scenario: str) -> None:
    broken = {**case(scenario)["expected"], **case(scenario)["broken"][0]["change"]}
    for output in (case(scenario)["expected"], broken):
        first, second = verdict(scenario, output), verdict(scenario, output)
        assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)  # no default=: plain JSON only
        assert isinstance(first["score"], float) and 0.0 <= first["score"] <= 1.0 and (first["score"] == 1.0) is first["valid"]


@pytest.mark.parametrize(
    ("raw", "valid"),
    [
        ({"origins": ["CLT", "IAD"], "destination": "AUS", "date": "2026-12-08"}, True),
        ({"origins": [], "destination": "AUS", "date": "2026-12-08"}, False),
        ({"origins": ["CLT", "CLT"], "destination": "AUS", "date": "2026-12-08"}, False),
        ({"origins": ["clt"], "destination": "AUS", "date": "2026-12-08"}, False),
        ({"origins": ["XXX"], "destination": "AUS", "date": "2026-12-08"}, False),  # well-formed, but not in the inventory
        ({"origins": ["CLT"], "destination": "AUS", "date": "2026-02-30"}, False),
    ],
)
def test_search_input_checks(raw: dict, valid: bool) -> None:
    assert verifier.verify_input("search_from_airports", build_output(raw, SearchInput))["valid"] is valid


def test_the_reference_tool_output_is_checked_against_the_oracle() -> None:
    good = verifier.verify_output("compute_compliant_booking", arguments("zurich-seminar"), reference("zurich-seminar"), ".")
    bad = verifier.verify_output("compute_compliant_booking", arguments("zurich-seminar"), reference("munich-workshop"), ".")
    assert good["valid"] is True and bad["valid"] is False
