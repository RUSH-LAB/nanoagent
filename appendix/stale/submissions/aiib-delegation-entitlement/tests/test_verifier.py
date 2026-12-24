"""The verifier against hand-written submissions (no agent): the brief's section 7 matrix. Correct,
incorrect, missing, consistency and verifier-caught malformed cases run through verify_task; shape
problems are refused by build_output before any verifier runs, exactly as in NanoAgent."""

import json

import pytest
from helpers import SCENARIOS, TASK, arguments, broken_output, case, reference, verdict
from slimconfig import build_output

import verifier
from contract import DelegationOutput, ItinerariesInput
from verifier.checks import fixtures
from verifier.delegation import judge

ORDER = [
    "reference-matches-oracle",
    "travelers-known",
    "travelers-unique",
    "travelers-complete",
    "approver-ids-known",
    "upgrade-levels-match-cabins",
    "allowed-matches-levels",
    "upgrade-approver-matches-levels",
    "differential-matches-levels",
    "no-self-approval",
    "entitled-cabin-correct",
    "funding-correct",
    "differential-correct",
    "pre-trip-approver-correct",
    "budget-holder-correct",
]
HANOI = case("hanoi-grid-mission")["expected"]


def edited(**edit):
    return broken_output(HANOI, edit)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_hand_written_answer_passes(scenario: str) -> None:
    result = verdict(scenario, case(scenario)["expected"])
    assert result["valid"] is True and result["score"] == 1.0, result["message"]
    assert [entry["id"] for entry in result["details"]["constraints"]] == ORDER
    assert all(entry["ok"] is True for entry in result["details"]["constraints"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_traveler_order_does_not_matter(scenario: str) -> None:
    expected = case(scenario)["expected"]
    assert verdict(scenario, {"travelers": expected["travelers"][::-1]})["valid"] is True


@pytest.mark.parametrize(
    ("scenario", "index"), [(scenario, index) for scenario in SCENARIOS for index in range(len(case(scenario)["broken"]))]
)
def test_each_broken_answer_fails_with_its_reason_code(scenario: str, index: int) -> None:
    broken = case(scenario)["broken"][index]
    expected = case(scenario)["expected"]
    result = verdict(scenario, broken_output(expected, broken["edit"]))
    assert result["valid"] is False
    assert result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])
    failing = [entry for entry in result["details"]["constraints"] if entry["ok"] is False]
    assert failing[0]["id"] == broken["reason"]
    assert 0.0 <= result["score"] < 1.0  # never full credit for a wrong answer


def test_partial_credit_is_the_fraction_of_exactly_right_travelers() -> None:
    one_wrong = verdict("hanoi-grid-mission", edited(set={"P7871": {"pre_trip_approver_id": "P7744"}}))
    assert one_wrong["valid"] is False and one_wrong["score"] == 0.75
    assert one_wrong["details"]["exact_travelers"] == ["P7623", "P7744", "P7755"]
    two_wrong = verdict("hanoi-grid-mission", edited(set={"P7871": {"pre_trip_approver_id": "P7744"}, "P7755": {"budget_holder_approver_id": None}}))
    assert two_wrong["score"] == 0.5


@pytest.mark.parametrize(
    ("edit", "reason", "score"),
    [
        ({"drop": "P7755"}, "travelers-complete", 0.75),  # three right of four members
        ({"duplicate": "P7623"}, "travelers-unique", 0.75),  # the repeated member earns nothing, even if both copies are right
        ({"add": "P7509"}, "travelers-known", 0.8),  # four right of five distinct ids submitted
        ({"add": "X1"}, "travelers-known", 0.8),
        ({"set": {"P7755": {"pre_trip_approver_id": "P751"}}}, "approver-ids-known", 0.75),  # one typo'd id costs one traveler
        ({"set": {"P7755": {"budget_holder_approver_id": "P0000"}}}, "approver-ids-known", 0.75),
    ],
)
def test_integrity_failures_cost_exactly_the_travelers_involved(edit: dict, reason: str, score: float) -> None:
    """A dropped, repeated, foreign or typo'd entry is wrong and the verdict invalid, but the other travelers'
    exact entries still earn their share (the review's 'one typo zeroes three perfect travelers' is gone)."""
    result = verdict("hanoi-grid-mission", broken_output(HANOI, edit))
    assert result["valid"] is False and result["message"].startswith(reason)
    assert result["score"] == score


def test_lazy_other_scenario_and_empty_answers_score_zero() -> None:
    """Nothing but exactly right entries earns credit: a one-size answer, another delegation's answer and an
    empty list all score 0.0."""
    lazy = {
        "travelers": [
            {**item, "entitled_cabin": "economy", "requested_cabin_allowed": True, "upgrade_levels": 0, "upgrade_approver_role": None,
             "funding_restriction": None, "cost_differential_cents": None, "pre_trip_approver_id": "P7001", "budget_holder_approver_id": None}
            for item in HANOI["travelers"]
        ]
    }
    assert verdict("hanoi-grid-mission", lazy)["score"] == 0.0
    foreign = verdict("hanoi-grid-mission", case("jakarta-toll-road-signing")["expected"])  # no traveler in common
    assert foreign["valid"] is False and foreign["score"] == 0.0 and foreign["message"].startswith("travelers-known")
    # Dhaka shares three travelers with Hanoi; Omar's entry happens to be identical in both delegations (business,
    # TAA P7623, no Budget Holder), so that one genuinely right entry earns its single share and nothing more.
    overlap = verdict("hanoi-grid-mission", case("dhaka-flood-resilience-mission")["expected"])
    assert overlap["valid"] is False and overlap["score"] == 0.25 and overlap["details"]["exact_travelers"] == ["P7744"]
    assert verdict("hanoi-grid-mission", {"travelers": []})["score"] == 0.0
    assert verdict("hanoi-grid-mission", {"travelers": HANOI["travelers"] * 3})["score"] == 0.0  # every member repeated


def test_wrong_in_either_direction_scores_the_same() -> None:
    """Economy for business costs the same as business for economy, and a differential too high the same as
    one too low: the whole traveler, nothing more."""
    up = {"entitled_cabin": "business", "upgrade_levels": 0, "requested_cabin_allowed": True, "upgrade_approver_role": None,
          "funding_restriction": None, "cost_differential_cents": None}
    down = {"entitled_cabin": "economy", "upgrade_levels": 1, "requested_cabin_allowed": False, "upgrade_approver_role": "TAA_WITH_BU_HEAD",
            "funding_restriction": "TRAVELER_PAYS_DIFFERENTIAL", "cost_differential_cents": 119400 - 36900}
    too_high = verdict("hanoi-grid-mission", edited(set={"P7871": up}))  # economy traveler called business
    too_low = verdict("hanoi-grid-mission", edited(set={"P7744": down}))  # business traveler called economy
    assert too_high["score"] == too_low["score"] == 0.75
    plus = verdict("hanoi-grid-mission", edited(set={"P7871": {"cost_differential_cents": 87601}}))
    minus = verdict("hanoi-grid-mission", edited(set={"P7871": {"cost_differential_cents": 87599}}))
    assert plus["score"] == minus["score"] == 0.75
    assert plus["message"].startswith("differential-correct: P7871 cost_differential_cents 87601 instead of 87600: on I730 the business fare 128800 minus the entitled economy fare 41200 is 87600 cents (C11)")
    assert minus["valid"] is False and plus["valid"] is False


def test_a_perfect_answer_with_one_extra_or_missing_traveler_is_never_valid() -> None:
    """The score is below 1.0 exactly when the verdict is invalid: valid is strict, the score is partial."""
    for edit in ({"add": "P7509"}, {"drop": "P7755"}, {"duplicate": "P7623"}):
        result = verdict("hanoi-grid-mission", broken_output(HANOI, edit))
        assert result["valid"] is False and result["score"] < 1.0
    assert verdict("hanoi-grid-mission", HANOI)["score"] == 1.0


def test_an_empty_list_is_missing_every_traveler() -> None:
    result = verdict("hanoi-grid-mission", {"travelers": []})
    assert result["message"] == (
        "travelers-complete: missing P7623, P7744, P7871, P7755: every delegation member needs an entry (C10)"
    )
    assert result["score"] == 0.0 and result["details"]["exact_travelers"] == []


def test_messages_name_the_rule_and_the_numbers() -> None:
    cabin = verdict("hanoi-grid-mission", edited(set={"P7744": {"entitled_cabin": "economy", "upgrade_levels": 1, "requested_cabin_allowed": False, "upgrade_approver_role": "TAA_WITH_BU_HEAD", "funding_restriction": "TRAVELER_PAYS_DIFFERENTIAL", "cost_differential_cents": 119400 - 36900}}))
    assert cabin["message"] == (
        "entitled-cabin-correct: P7744 entitled_cabin economy instead of business: cumulative in-air 150 + 90 = 240 min "
        "(layover 110 min not counted) is >= 240, so business (s. 5.2.1, C1-C3); grade senior_professional with "
        "senior_role none adds nothing (+2 more failing checks)"
    )
    short = verdict("hanoi-grid-mission", edited(set={"P7623": {"entitled_cabin": "business"}}))
    assert "239 min is < 240, so economy" in short["message"]
    walk = verdict("hanoi-grid-mission", edited(set={"P7871": {"pre_trip_approver_id": "P7744"}}))
    assert walk["message"].endswith(
        "P7871 reports to P7744 (senior_professional, below Manager grade), so walk up reports_to to P7623 (manager) (s. 4.1.2, C7)"
    )
    vp = verdict("jakarta-toll-road-signing", broken_output(case("jakarta-toll-road-signing")["expected"], {"set": {"P7342": {"pre_trip_approver_id": "P7315"}}}))
    assert "P7342 is a Vice President, so the President P7001 is the TAA (s. 4.1.1)" in vp["message"]


def test_each_failing_constraint_carries_expected_and_actual() -> None:
    result = verdict("hanoi-grid-mission", edited(set={"P7871": {"pre_trip_approver_id": "P7744"}, "P7623": {"pre_trip_approver_id": "P7001"}}))
    failing = next(entry for entry in result["details"]["constraints"] if entry["ok"] is False)
    assert failing["id"] == "pre-trip-approver-correct"
    assert failing["expected"] == {"P7623": "P7509", "P7871": "P7623"}
    assert failing["actual"] == {"P7623": "P7001", "P7871": "P7744"}
    assert result["message"].endswith("(+1 more travelers)")


def test_a_failed_stage_leaves_later_stages_unchecked() -> None:
    result = verdict("hanoi-grid-mission", edited(drop="P7623"))
    states = {entry["id"]: entry["ok"] for entry in result["details"]["constraints"]}
    assert states["travelers-complete"] is False
    assert all(states[identifier] is None for identifier in ORDER[5:])
    assert result["score"] == 0.75  # the three listed travelers are still exactly right


def test_a_wrong_answer_key_is_caught_before_the_submission() -> None:
    wrong_key = build_output(edited(set={"P7623": {"entitled_cabin": "business"}}), DelegationOutput)
    result = verifier.verify_task(TASK, arguments("hanoi-grid-mission"), build_output(HANOI, DelegationOutput), wrong_key, ".")
    assert result["valid"] is False and result["message"].startswith("reference-matches-oracle")
    assert result["score"] == 0.0  # a broken plugin earns the agent nothing: documented in the module docstring


def test_without_a_pinned_reference_the_oracle_still_decides() -> None:
    assert verdict("hanoi-grid-mission", HANOI, pinned=False)["valid"] is True
    assert verdict("hanoi-grid-mission", edited(set={"P7623": {"entitled_cabin": "business"}}), pinned=False)["valid"] is False


GOOD = HANOI["travelers"][0]


@pytest.mark.parametrize(
    "raw",
    [
        {"travelers": [{**GOOD, "upgrade_levels": "0"}]},  # a count as a string
        {"travelers": [{**GOOD, "upgrade_levels": 0.0}]},  # a float for an int
        {"travelers": [{**GOOD, "upgrade_levels": True}]},
        {"travelers": [{**GOOD, "entitled_cabin": "Economy"}]},  # wrong case
        {"travelers": [{**GOOD, "entitled_cabin": "first"}]},  # never an entitlement
        {"travelers": [{**GOOD, "entitled_cabin": "premium_economy"}]},  # not in this policy
        {"travelers": [{**GOOD, "upgrade_approver_role": "PRESIDENT"}]},  # unknown Enum value
        {"travelers": [{**GOOD, "funding_restriction": "NON_UGC_ONLY"}]},
        {"travelers": [{**GOOD, "cost_differential_cents": 876.0}]},  # cents are int
        {"travelers": [{**GOOD, "cost_differential_cents": "87600"}]},
        {"travelers": [{key: value for key, value in GOOD.items() if key != "cost_differential_cents"}]},
        {"travelers": [{key: value for key, value in GOOD.items() if key != "budget_holder_approver_id"}]},  # nullable still required
        {"travelers": [{**GOOD, "rationale": "short flight"}]},  # extra field
        {"travelers": [{**GOOD, "pre_trip_approver_id": None}]},  # null for a non-optional field
        {"travelers": GOOD},  # an object, not a list
        {"travelers": [GOOD], "notes": "done"},
        [GOOD],  # not an object
    ],
)
def test_malformed_outputs_are_refused_before_the_verifier(raw) -> None:
    with pytest.raises(ValueError):
        build_output(raw, DelegationOutput)


def test_non_json_output_never_parses() -> None:
    with pytest.raises(json.JSONDecodeError):
        json.loads("{travelers: [P7623 economy]}")


@pytest.mark.parametrize(
    ("arguments_value", "output_value"),
    [(None, None), ("nonsense", 7), (arguments("hanoi-grid-mission"), None), (arguments("hanoi-grid-mission"), {"travelers": [{"traveler_id": "P7623"}]})],
)
def test_the_verifier_never_raises(arguments_value, output_value) -> None:
    result = verifier.verify_task(TASK, arguments_value, output_value, None, ".")
    assert result["valid"] is False and result["message"].startswith("verifier-error")


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_verdicts_are_deterministic_plain_json(scenario: str) -> None:
    broken = broken_output(case(scenario)["expected"], case(scenario)["broken"][0]["edit"])
    for output in (case(scenario)["expected"], broken):
        first, second = verdict(scenario, output), verdict(scenario, output)
        assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)  # no default=: plain JSON only
        assert isinstance(first["score"], float) and 0.0 <= first["score"] <= 1.0


@pytest.mark.parametrize(
    ("raw", "valid"),
    [
        ({"itinerary_ids": ["I730", "I923"]}, True),
        ({"itinerary_ids": []}, False),
        ({"itinerary_ids": ["I730", "I730"]}, False),
        ({"itinerary_ids": ["i730"]}, False),
        ({"itinerary_ids": ["730"]}, False),
    ],
)
def test_itinerary_input_checks(raw: dict, valid: bool) -> None:
    assert verifier.verify_input("get_itineraries", build_output(raw, ItinerariesInput))["valid"] is valid


def test_the_reference_tool_output_is_checked_against_the_oracle() -> None:
    good = verifier.verify_output("compute_delegation_entitlements", arguments("seoul-cofinancing-roundtable"), reference("seoul-cofinancing-roundtable"), ".")
    bad = verifier.verify_output("compute_delegation_entitlements", arguments("seoul-cofinancing-roundtable"), reference("hanoi-grid-mission"), ".")
    assert good["valid"] is True and bad["valid"] is False


def test_an_unknown_task_or_tool_id_is_a_failed_verdict_not_an_exception() -> None:
    gold = build_output(HANOI, DelegationOutput)
    for result in (
        verifier.verify_task("entitle-delegation", arguments("hanoi-grid-mission"), gold, None, "."),
        verifier.verify_input("lookup_itineraries", None),
        verifier.verify_output("lookup_itineraries", None, None, "."),
    ):
        assert result["valid"] is False and result["message"].startswith("verifier-error")


def test_an_unknown_scenario_is_a_failed_verdict_not_an_exception() -> None:
    result = verifier.verify_task(TASK, {"scenario": "mars-landing"}, HANOI, None, ".")
    assert result["valid"] is False and result["message"].startswith("verifier-error")


def test_a_negative_upgrade_level_is_inconsistent_with_the_cabins() -> None:
    result = verdict("hanoi-grid-mission", edited(set={"P7871": {"upgrade_levels": -1}}))
    assert result["message"].startswith("upgrade-levels-match-cabins: P7871 upgrade_levels -1, but requested business")
    assert result["score"] == 0.75


@pytest.mark.parametrize(
    ("edit", "needle"),
    [
        ({"P7871": {"cost_differential_cents": None}}, "P7871 cost_differential_cents None with upgrade_levels 1: an upgrade costs the traveler the positive fare difference (C11)"),
        ({"P7871": {"cost_differential_cents": 0}}, "P7871 cost_differential_cents 0 with upgrade_levels 1"),
        ({"P7871": {"cost_differential_cents": -87600}}, "P7871 cost_differential_cents -87600 with upgrade_levels 1"),
        ({"P7623": {"cost_differential_cents": 1}}, "P7623 cost_differential_cents 1 with upgrade_levels 0: no upgrade, so null (C11)"),
    ],
)
def test_a_differential_must_fit_the_entrys_own_upgrade(edit: dict, needle: str) -> None:
    result = verdict("hanoi-grid-mission", edited(set=edit))
    assert result["valid"] is False and result["message"].startswith("differential-matches-levels: " + needle)
    assert result["score"] == 0.75


def test_nullable_fields_are_null_exactly_when_nothing_applies() -> None:
    """Across every scenario's answer key: the upgrade approver and the funding restriction are set exactly
    when upgrade_levels is above 0, and the Budget Holder exactly when the traveler is from another unit."""
    for scenario in SCENARIOS:
        world, facts = fixtures(scenario)
        for item in case(scenario)["expected"]["travelers"]:
            upgrade = item["upgrade_levels"] > 0
            assert (item["upgrade_approver_role"] is not None) is upgrade
            assert (item["funding_restriction"] is not None) is upgrade
            assert (item["cost_differential_cents"] is not None) is upgrade
            assert item["cost_differential_cents"] is None or item["cost_differential_cents"] > 0
            assert item["requested_cabin_allowed"] is (not upgrade)
            cross_unit = world["people"][item["traveler_id"]]["business_unit"] != facts["planning_unit"]
            assert (item["budget_holder_approver_id"] is not None) is cross_unit
            assert item["traveler_id"] not in (item["pre_trip_approver_id"], item["budget_holder_approver_id"])


def test_an_empty_delegation_accepts_only_an_empty_answer() -> None:
    world, facts = fixtures("hanoi-grid-mission")
    empty = {**facts, "travelers": []}
    assert judge(world, empty, {"travelers": []}, None, [])["valid"] is True
    extra = judge(world, empty, {"travelers": []}, None, HANOI["travelers"][:1])
    assert extra["valid"] is False and extra["score"] == 0.0 and extra["message"].startswith("travelers-known")


@pytest.mark.parametrize(
    ("scenario", "edit", "needle"),
    [
        ("jakarta-toll-road-signing", {"P7001": {"senior_role": "none"}}, "no person has senior_role president"),  # the VPs' TAA
        ("hanoi-grid-mission", {"P7744": {"reports_to": "P7871"}}, "loops through"),  # a reports_to cycle below Chloe
        ("hanoi-grid-mission", {"P7744": {"reports_to": "P0000"}}, "P0000"),  # a supervisor who does not exist
        ("hanoi-grid-mission", {"P7623": {"reports_to": None}}, "not the President"),  # a root below the President
    ],
)
def test_a_broken_org_chart_is_a_verifier_error_not_an_exception(monkeypatch, scenario: str, edit: dict, needle: str) -> None:
    """The bundled chart is checked by org_problems; should it ever break, verify_task must still return a verdict."""
    from verifier import delegation

    original = delegation.fixtures

    def broken(scenario_id):
        world, scenario = original(scenario_id)
        people = {pid: dict(record) for pid, record in world["people"].items()}
        for pid, changes in edit.items():
            people[pid].update(changes)
        return {**world, "people": people}, scenario

    monkeypatch.setattr(delegation, "fixtures", broken)
    result = verdict(scenario, case(scenario)["expected"])
    assert result["valid"] is False and result["score"] == 0.0
    assert result["message"].startswith("verifier-error") and needle in result["message"]
    json.dumps(result)


def test_many_duplicates_are_reported_quickly() -> None:
    flooded = {"travelers": HANOI["travelers"] * 5000}
    result = verdict("hanoi-grid-mission", flooded)
    assert result["message"] == "travelers-unique: listed more than once: P7623, P7744, P7755, P7871"
    assert result["score"] == 0.0
