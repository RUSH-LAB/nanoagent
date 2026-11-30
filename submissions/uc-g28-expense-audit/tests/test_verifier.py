"""The verifier against hand-written submissions (no agent): the brief's section 7 matrix. Correct,
incorrect, missing, consistency and verifier-caught malformed cases run through verify_task; shape
problems are refused by build_output before any verifier runs, exactly as in NanoAgent."""

import json

import pytest
from helpers import SCENARIOS, TASK, arguments, broken_output, case, reference, report, verdict
from slimconfig import build_output, plain_output

import verifier
from contract import ExpenseReportOutput, ScenarioInput, UcAuditOutput
from plugin import get_expense_report

ORDER = [
    "reference-matches-oracle",
    "flag-lines-known",
    "flag-lines-unique",
    "total-within-claim",
    "total-consistent-with-flags",
    "flagged-lines-correct",
    "reasons-correct",
    "total-correct",
]
SCORED_ZERO = ORDER[:1]  # a broken answer key
INTEGRITY = ORDER[1:3]  # an unknown or repeated line_id: the score is capped
SD = case("san-diego-entomologist")["expected"]
SF = case("san-francisco-archivist")["expected"]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_hand_written_answer_passes(scenario: str) -> None:
    result = verdict(scenario, case(scenario)["expected"])
    assert result["valid"] is True and result["score"] == 1.0, result["message"]
    assert [entry["id"] for entry in result["details"]["constraints"]] == ORDER
    assert all(entry["ok"] is True for entry in result["details"]["constraints"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_flag_order_does_not_matter(scenario: str) -> None:
    expected = case(scenario)["expected"]
    flipped = {**expected, "flags": expected["flags"][::-1]}
    assert verdict(scenario, flipped)["valid"] is True


@pytest.mark.parametrize(
    ("scenario", "index"), [(scenario, index) for scenario in SCENARIOS for index in range(len(case(scenario)["broken"]))]
)
def test_each_broken_answer_fails_with_its_reason_code(scenario: str, index: int) -> None:
    broken = case(scenario)["broken"][index]
    result = verdict(scenario, broken_output(case(scenario)["expected"], broken["edit"]))
    assert result["valid"] is False
    assert result["message"].split(":")[0] == broken["reason"], (broken["why"], result["message"])
    failing = [entry for entry in result["details"]["constraints"] if entry["ok"] is False]
    assert failing[0]["id"] == broken["reason"]
    if broken["reason"] in SCORED_ZERO:
        assert result["score"] == 0.0
    elif broken["reason"] in INTEGRITY:
        assert 0.0 <= result["score"] <= 0.5
    else:
        assert 0.0 <= result["score"] < 1.0


def test_partial_credit_is_the_share_of_right_decisions_and_total() -> None:
    # San Francisco's oracle flags 4 lines; with the total that is 5 decisions. Dropping L05 gets L05 and the total wrong.
    one = verdict("san-francisco-archivist", broken_output(SF, {"drop_flag": ["L05"], "set_total": 40179}))
    assert one["score"] == 3 / 5
    reason_only = verdict("san-francisco-archivist", broken_output(SF, {"set_reason": {"L07": "mie_over_cap"}}))
    assert reason_only["score"] == 4 / 5 and reason_only["message"].startswith("reasons-correct")
    # A line only the submission flags is a wrong decision too: 4 right of 5 flagged + the total = 4 / 6.
    extra = verdict("san-francisco-archivist", broken_output(SF, {"add_flag": [["L02", "missing_receipt"]], "set_total": 32030}))
    assert extra["score"] == 4 / 6


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_a_wrong_total_costs_the_same_in_either_direction(scenario: str) -> None:
    """The review's quirk: with the right flags, a cent too few used to score 0.5 and a cent too many 0.0 (it
    fails the consistency check instead of the total check). Now every wrong total is one wrong decision,
    whichever constraint names it, so +1, -1, 0, the claim and a negative total all score the same."""
    expected = case(scenario)["expected"]
    claimed = sum(line["amount_cents"] for line in report(scenario)["lines"])
    right = expected["total_reimbursable_cents"]
    flags = len(expected["flags"])
    scores = {}
    for total in (right - 1, right + 1, 0, claimed, claimed + 1, -1, right * 2):
        if total == right:
            continue
        result = verdict(scenario, {**expected, "total_reimbursable_cents": total})
        assert result["valid"] is False
        scores[total] = result["score"]
    assert set(scores.values()) == {flags / (flags + 1)}, scores


def test_the_constraint_named_still_depends_on_the_direction_but_the_score_does_not() -> None:
    low = verdict("san-diego-entomologist", {**SD, "total_reimbursable_cents": 180125})
    high = verdict("san-diego-entomologist", {**SD, "total_reimbursable_cents": 180127})
    assert low["message"].startswith("total-correct") and high["message"].startswith("total-consistent-with-flags")
    assert low["score"] == high["score"] == 0.5


def test_an_unknown_line_caps_the_score_and_counts_as_a_wrong_decision() -> None:
    """Stage 1: the right four flags plus a typo'd L99 would be 4 right of 5 decisions + the total = 5 / 6; the
    integrity failure caps that at 0.5. A duplicate flag of a right line is counted once, then capped."""
    typo = verdict("san-francisco-archivist", broken_output(SF, {"add_flag": [["L99", "personal_expense"]]}))
    assert typo["message"].startswith("flag-lines-known") and typo["score"] == 0.5
    twice = verdict("san-francisco-archivist", broken_output(SF, {"duplicate_flag": ["L05"]}))
    assert twice["message"].startswith("flag-lines-unique") and twice["score"] == 0.5
    # The cap never lifts a poor answer: an unknown line on top of nothing else right still scores 0.
    nothing = verdict("san-francisco-archivist", {"flags": [{"line_id": "L99", "reason": "personal_expense"}], "total_reimbursable_cents": 1})
    assert nothing["score"] == 0.0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_lazy_answers_earn_nothing(scenario: str) -> None:
    """Empty flags with a zero total, with the claim, or with a round guess: no decision is right."""
    claimed = sum(line["amount_cents"] for line in report(scenario)["lines"])
    expected = case(scenario)["expected"]
    for total in (0, claimed, 1, -1):
        if total == expected["total_reimbursable_cents"]:
            continue  # only a scenario with no cuts has the claim as its answer; that one is not lazy
        result = verdict(scenario, {"flags": [], "total_reimbursable_cents": total})
        assert result["valid"] is False and result["score"] == 0.0, (total, result["message"])


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_another_scenarios_answer_scores_at_or_near_zero(scenario: str) -> None:
    """Submitting a different scenario's gold answer: at most one coincidental line can match, so the score
    stays under 1/3, and most pairs score exactly 0."""
    own = case(scenario)["expected"]
    for other in SCENARIOS:
        answer = case(other)["expected"]
        if answer == own:
            continue
        result = verdict(scenario, answer)
        assert result["valid"] is False
        assert result["score"] <= 1 / 3, (other, result["score"])


def test_an_empty_answer_is_missing_every_flag_and_earns_nothing() -> None:
    result = verdict("san-francisco-archivist", {"flags": [], "total_reimbursable_cents": 56379})
    assert result["message"] == (
        "flagged-lines-correct: L03 should be flagged missing_receipt: L03 host_gift of 2500 cents has no receipt: "
        "a host gift of 2500 cents or more needs a receipt (rule 3) (+3 more lines) (+1 more failing checks)"
    )
    assert result["score"] == 0.0


@pytest.mark.parametrize("scenario", [scenario for scenario in SCENARIOS if case(scenario)["expected"]["flags"]])
def test_flagging_nothing_and_paying_everything_scores_zero(scenario: str) -> None:
    """No loophole: on a report with lines to flag, an empty flag list with the claimed total is consistent
    (stages 1 and 2 pass) but earns no partial credit, since none of the lines it should have flagged is right."""
    claimed = sum(line["amount_cents"] for line in report(scenario)["lines"])
    result = verdict(scenario, {"flags": [], "total_reimbursable_cents": claimed})
    assert result["valid"] is False and result["message"].startswith("flagged-lines-correct")
    assert result["score"] == 0.0


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_flagging_every_line_cannot_outscore_the_lines_it_gets_right(scenario: str) -> None:
    """No loophole the other way: flagging every line (with the oracle's reasons where there is one) and paying
    nothing is consistent, but every extra flag is a wrong decision, so the score is at most the share of the
    right flags among all flagged lines plus the total, and the verdict is invalid whenever a line is paid."""
    expected = case(scenario)["expected"]
    wanted = {flag["line_id"]: flag["reason"] for flag in expected["flags"]}
    ids = [line["line_id"] for line in report(scenario)["lines"]]
    everything = {"flags": [{"line_id": lid, "reason": wanted.get(lid, "personal_expense")} for lid in ids], "total_reimbursable_cents": 0}
    result = verdict(scenario, everything)
    assert result["valid"] is False and result["message"].startswith("flagged-lines-correct")
    assert result["score"] == len(wanted) / (len(ids) + 1)


def test_messages_name_the_rule_and_the_numbers() -> None:
    sd = verdict("san-diego-entomologist", broken_output(SD, {"drop_flag": ["L11"], "set_total": 180127}))
    assert sd["message"] == (
        "flagged-lines-correct: L11 should be flagged mie_over_cap: 2026-09-16 M&IE cap 9200 (rule 5, C3): "
        "L09 2100 + L10 500 + L11 6601 = 9201 > 9200, so L11 pays 6600 (+1 more failing checks)"
    )
    exact = verdict("san-diego-entomologist", broken_output(SD, {"add_flag": [["L08", "mie_over_cap"]], "set_total": 180125}))
    assert "L08 is paid in full, so it is not flagged: 2026-09-15 M&IE cap 9200 (rule 5, C3): L06 1850 + L07 2400 + L08 4950 = 9200 <= 9200" in exact["message"]
    la = verdict("los-angeles-board-member", {"flags": [], "total_reimbursable_cents": 65215})
    assert "trip 1439 min < 1440 with an overnight stay: one 9200 cap for the whole trip" in la["message"]
    assert "2350 + L04 5400 + L05 2050 = 9800 > 9200, so L05 pays 1450" in la["message"]
    seattle = verdict("seattle-clinical-researcher", {"flags": [], "total_reimbursable_cents": 460931})
    assert "trip 43200 min >= 43200: 2026-07-18 per diem 16600 - room 11800 = 4800 for M&IE (C7)" in seattle["message"]
    dc = case("east-coast-recruiter")["expected"]
    hotel = verdict("east-coast-recruiter", broken_output(dc, {"drop_flag": ["L05"], "set_total": 294567}))
    assert "L05 room 33301 per night > the 33300 cap (rule 4): pays 1 x 33300 + 4996 taxes and fees = 38296" in hotel["message"]
    boston = case("boston-keynote-speaker")["expected"]
    cabin = verdict("boston-keynote-speaker", broken_output(boston, {"add_flag": [["L01", "non_coach_unjustified"]], "set_total": 174420}))
    assert "L01 is paid in full, so it is not flagged: L01 business fare with overnight_no_normal_rest, a listed circumstance (rule 7)" in cabin["message"]
    total = verdict("boston-keynote-speaker", broken_output(boston, {"set_total": 234420}))
    assert total["message"] == "total-correct: total 234420 instead of 276220 (claimed 373420 L06 -97200 = 276220; off by -41800)"


def test_each_failing_constraint_carries_expected_and_actual() -> None:
    result = verdict("san-francisco-archivist", broken_output(SF, {"set_reason": {"L07": "mie_over_cap", "L03": "duplicate_line"}}))
    failing = next(entry for entry in result["details"]["constraints"] if entry["ok"] is False)
    assert failing["id"] == "reasons-correct"
    assert failing["expected"] == {"L03": "missing_receipt", "L07": "missing_receipt"}
    assert failing["actual"] == {"L03": "duplicate_line", "L07": "mie_over_cap"}
    assert result["message"].endswith("(+1 more lines)")


def test_a_failed_stage_leaves_later_stages_unchecked() -> None:
    result = verdict("san-diego-entomologist", broken_output(SD, {"duplicate_flag": ["L11"]}))
    states = {entry["id"]: entry["ok"] for entry in result["details"]["constraints"]}
    assert states["flag-lines-unique"] is False
    assert all(states[identifier] is None for identifier in ORDER[3:])
    assert result["score"] == 0.5  # the right flag and total, capped for the integrity failure


@pytest.mark.parametrize(
    ("total", "reason"),
    [(-1, "total-within-claim"), (180128, "total-within-claim"), (173525, "total-consistent-with-flags"), (173526, "total-correct"), (180126, None), (180127, "total-consistent-with-flags")],
)
def test_total_bounds(total: int, reason) -> None:
    """San Diego claims 180127; unflagged lines sum to 173526; one flagged line loses at least a cent."""
    result = verdict("san-diego-entomologist", {**SD, "total_reimbursable_cents": total})
    if reason is None:
        assert result["valid"] is True
    else:
        assert result["valid"] is False and result["message"].startswith(reason), result["message"]


def test_a_wrong_answer_key_is_caught_before_the_submission() -> None:
    wrong_key = build_output(broken_output(SD, {"set_total": 180000}), UcAuditOutput)
    result = verifier.verify_task(TASK, arguments("san-diego-entomologist"), build_output(SD, UcAuditOutput), wrong_key, ".")
    assert result["valid"] is False and result["message"].startswith("reference-matches-oracle")


def test_without_a_pinned_reference_the_oracle_still_decides() -> None:
    assert verdict("san-diego-entomologist", SD, pinned=False)["valid"] is True
    assert verdict("san-diego-entomologist", {**SD, "flags": []}, pinned=False)["valid"] is False


GOOD = SD["flags"][0]


@pytest.mark.parametrize(
    "raw",
    [
        {"flags": [GOOD], "total_reimbursable_cents": "180126"},  # cents as a string
        {"flags": [GOOD], "total_reimbursable_cents": 180126.0},  # a float for an int
        {"flags": [GOOD], "total_reimbursable_cents": True},
        {"flags": [GOOD], "total_reimbursable_cents": None},  # null for a required field
        {"flags": [{**GOOD, "reason": "MIE_OVER_CAP"}], "total_reimbursable_cents": 180126},  # wrong case
        {"flags": [{**GOOD, "reason": "over_daily_cap"}], "total_reimbursable_cents": 180126},  # unknown Enum value
        {"flags": [{**GOOD, "reason": "ok"}], "total_reimbursable_cents": 180126},  # no "ok" code
        {"flags": [{"line_id": "L11"}], "total_reimbursable_cents": 180126},  # missing field
        {"flags": [{**GOOD, "reimbursable_cents": 6600}], "total_reimbursable_cents": 180126},  # extra field
        {"flags": [{**GOOD, "line_id": 11}], "total_reimbursable_cents": 180126},
        {"flags": GOOD, "total_reimbursable_cents": 180126},  # an object, not a list
        {"flags": [GOOD]},
        {"flags": [GOOD], "total_reimbursable_cents": 180126, "notes": "one cent"},
        [GOOD],  # not an object
    ],
)
def test_malformed_outputs_are_refused_before_the_verifier(raw) -> None:
    with pytest.raises(ValueError):
        build_output(raw, UcAuditOutput)


def test_non_json_output_never_parses() -> None:
    with pytest.raises(json.JSONDecodeError):
        json.loads("{flags: [L11 mie_over_cap], total: 1801.26}")


def cyclic_dict():
    output = {"flags": [], "total_reimbursable_cents": 0}
    output["flags"].append(output)
    return output


def cyclic_list():
    flags = []
    flags.append(flags)
    return {"flags": flags, "total_reimbursable_cents": 0}


@pytest.mark.parametrize(
    ("arguments_value", "output_value"),
    [
        (None, None),
        ("nonsense", 7),
        (arguments("san-diego-entomologist"), None),
        (arguments("san-diego-entomologist"), {"flags": [{"line_id": "L11"}], "total_reimbursable_cents": 1}),
        (arguments("san-diego-entomologist"), {"flags": "L11", "total_reimbursable_cents": 1}),
        (arguments("san-diego-entomologist"), {"flags": [], "total_reimbursable_cents": 1.5}),
        (arguments("san-diego-entomologist"), {"flags": [{"line_id": ["L11"], "reason": "x"}], "total_reimbursable_cents": 1}),
        (arguments("san-diego-entomologist"), cyclic_dict()),
        (arguments("san-diego-entomologist"), cyclic_list()),
        ({"scenario": "../../etc/passwd"}, SD),
        ({"scenario": ["san-diego-entomologist"]}, SD),
    ],
)
def test_the_verifier_never_raises(arguments_value, output_value) -> None:
    result = verifier.verify_task(TASK, arguments_value, output_value, None, ".")
    assert result["valid"] is False and result["message"].startswith("verifier-error")
    json.dumps(result)


def test_a_cyclic_argument_or_reference_is_a_verdict_not_an_exception() -> None:
    loop = {}
    loop["scenario"] = loop
    for result in (
        verifier.verify_task(TASK, loop, SD, None, "."),
        verifier.verify_task(TASK, arguments("san-diego-entomologist"), SD, cyclic_dict(), "."),
        verifier.verify_output("compute_uc_audit", arguments("san-diego-entomologist"), cyclic_list(), "."),
        verifier.verify_output("get_expense_report", loop, loop, "."),
    ):
        assert result["valid"] is False and result["message"].startswith("verifier-error")


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_verdicts_are_deterministic_plain_json(scenario: str) -> None:
    broken = broken_output(case(scenario)["expected"], case(scenario)["broken"][0]["edit"])
    for output in (case(scenario)["expected"], broken):
        first, second = verdict(scenario, output), verdict(scenario, output)
        assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)  # no default=: plain JSON only
        assert isinstance(first["score"], float) and 0.0 <= first["score"] <= 1.0


def test_the_reference_tool_output_is_checked_against_the_oracle() -> None:
    good = verifier.verify_output("compute_uc_audit", arguments("boston-keynote-speaker"), reference("boston-keynote-speaker"), ".")
    bad = verifier.verify_output("compute_uc_audit", arguments("boston-keynote-speaker"), reference("sacramento-policy-analyst"), ".")
    assert good["valid"] is True and bad["valid"] is False


def test_a_changed_report_is_caught() -> None:
    given = build_output({"scenario": "oakland-budget-analyst"}, ScenarioInput)
    made = plain_output(get_expense_report(given))
    assert verifier.verify_output("get_expense_report", given, build_output(made, ExpenseReportOutput), ".")["valid"] is True
    made["lines"][5]["receipt_id"] = "R-FAKE-0001"
    changed = verifier.verify_output("get_expense_report", given, build_output(made, ExpenseReportOutput), ".")
    assert changed["valid"] is False and changed["message"].endswith("at lines")
    assert verifier.verify_input("get_expense_report", given)["valid"] is True


def test_an_unknown_task_or_tool_id_is_a_failed_verdict_not_an_exception() -> None:
    gold = build_output(SD, UcAuditOutput)
    for result in (
        verifier.verify_task("audit-expense-report", arguments("san-diego-entomologist"), gold, None, "."),
        verifier.verify_task(None, None, None, None, "."),
        verifier.verify_task(["audit-uc-expense-report"], None, None, None, "."),
        verifier.verify_input("lookup_receipts", None),
        verifier.verify_output("lookup_receipts", None, None, "."),
        verifier.verify_output("get_expense_report", None, None, "."),
    ):
        assert result["valid"] is False and result["message"].startswith("verifier-error")


def test_an_unknown_scenario_is_a_failed_verdict_not_an_exception() -> None:
    result = verifier.verify_task(TASK, {"scenario": "mars-landing"}, SD, None, ".")
    assert result["valid"] is False
    assert result["message"] == "verifier-error: ValueError(\"unknown scenario 'mars-landing': no bundled report\")"
    assert "FileNotFoundError" not in result["message"]


def test_a_reason_outside_the_enum_is_a_shape_problem_even_past_build_output() -> None:
    """build_output refuses it first in NanoAgent; the verifier still checks, so a raw dict cannot slip a bogus reason in."""
    bogus = {"flags": [{"line_id": "L11", "reason": "over_daily_cap"}], "total_reimbursable_cents": 180126}
    result = verifier.verify_task(TASK, arguments("san-diego-entomologist"), bogus, None, ".")
    assert result["valid"] is False and result["score"] == 0.0
    assert result["message"].startswith("verifier-error: a flag's reason 'over_daily_cap' is not an AuditReason")


def test_a_wrong_reason_on_a_line_that_is_flagged_rightly_is_its_own_failure() -> None:
    result = verdict("oakland-budget-analyst", broken_output(case("oakland-budget-analyst")["expected"], {"set_reason": {"L06": "duplicate_line"}}))
    assert result["message"] == (
        "reasons-correct: L06 reason duplicate_line instead of missing_receipt: L06 local_transport of 7500 cents has no "
        "receipt: a local_transport line of 7500 cents or more needs a receipt (rule 3)"
    )


def test_every_line_detail_is_reported() -> None:
    result = verdict("san-diego-entomologist", SD)
    lines = result["details"]["lines"]
    assert [item["line_id"] for item in lines] == [line["line_id"] for line in report("san-diego-entomologist")["lines"]]
    assert sum(item["reimbursable_cents"] for item in lines) == SD["total_reimbursable_cents"]
