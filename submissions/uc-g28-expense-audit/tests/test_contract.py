"""Structured input and structured output: every contract field is typed and described, every policy fact
reaches the agent in a typed field (never only in prose), lists say their order, nullable fields say what
null means, money and minutes are ints, and nothing the verifier grades is free text."""

import dataclasses
import typing
from enum import Enum

import contract
from contract import (
    AirCabin,
    AirfareDetail,
    AuditReason,
    CabinJustification,
    ExpenseCategory,
    ExpenseLine,
    ExpenseReportOutput,
    IncurredFor,
    LineFlag,
    LodgingDetail,
    ScenarioInput,
    UcAuditOutput,
    UcScenario,
)

CONTRACT_CLASSES = [
    value
    for value in vars(contract).values()
    if isinstance(value, type) and dataclasses.is_dataclass(value) and value.__module__ == contract.__name__
]


def annotated_fields(cls):
    """(name, type, description) for every field, from the class's Annotated hints."""
    hints = typing.get_type_hints(cls, include_extras=True)
    for field in dataclasses.fields(cls):
        hint = hints[field.name]
        assert typing.get_origin(hint) is typing.Annotated, f"{cls.__name__}.{field.name} is not Annotated"
        base, *metadata = typing.get_args(hint)
        yield field.name, base, metadata[0]


def types_of(cls):
    return {name: base for name, base, _ in annotated_fields(cls)}


def test_every_field_is_annotated_with_a_description() -> None:
    assert len(CONTRACT_CLASSES) == 8
    for cls in CONTRACT_CLASSES:
        for name, _, description in annotated_fields(cls):
            assert isinstance(description, str) and len(description.split()) >= 3, f"{cls.__name__}.{name}"


def test_the_task_input_is_one_scenario_enum() -> None:
    assert types_of(ScenarioInput) == {"scenario": UcScenario}
    assert len(UcScenario) == 11


def test_every_policy_fact_reaches_the_agent_in_a_typed_field() -> None:
    header, item = types_of(ExpenseReportOutput), types_of(ExpenseLine)
    assert header["total_trip_minutes"] is int  # rules 5, 6, 8; C4, C5
    assert header["federal_combined_per_diem_cents"] is int  # rule 8, C7
    assert header["departure_local"] is str and header["return_local"] is str  # YYYY-MM-DDTHH:MM
    assert header["lines"] == list[ExpenseLine]
    assert item["category"] is ExpenseCategory and item["incurred_for"] is IncurredFor  # rules 2-9
    assert item["amount_cents"] is int and item["date"] is str  # C3 groups by date
    assert item["receipt_id"] == (str | None)  # rules 1, 3; C2
    assert item["airfare"] == (AirfareDetail | None) and item["lodging"] == (LodgingDetail | None)
    assert types_of(AirfareDetail) == {"cabin": AirCabin, "coach_fare_cents": int, "cabin_justification": CabinJustification}
    assert types_of(LodgingDetail) == {
        "nights": int,
        "nightly_rate_cents": int,
        "taxes_and_fees_cents": int,
        "conference_hotel": bool,
        "price_comparison_attached": bool,
    }
    assert {member.value for member in CabinJustification} >= {
        "only_service_offered",
        "coach_costlier_or_longer",
        "overnight_no_normal_rest",
        "disability_or_medical_need",
        "chancellor_written_authorization",
    }  # rule 7's four listed circumstances and the Chancellor's authorization


def test_the_graded_output_has_no_free_text() -> None:
    assert types_of(UcAuditOutput) == {"flags": list[LineFlag], "total_reimbursable_cents": int}
    assert types_of(LineFlag) == {"line_id": str, "reason": AuditReason}  # a line id, checked against the report
    assert "ok" not in {member.value for member in AuditReason}  # only lines not paid in full are listed


def test_enums_are_str_valued_and_money_is_int() -> None:
    for value in vars(contract).values():
        if isinstance(value, type) and issubclass(value, Enum) and value.__module__ == contract.__name__:
            assert all(isinstance(member.value, str) for member in value)
    for cls in CONTRACT_CLASSES:
        for name, base, _ in annotated_fields(cls):
            assert base is not float, f"{cls.__name__}.{name}"
            if name.endswith(("_cents", "_minutes")) or name == "nights":
                assert base is int, f"{cls.__name__}.{name}"


def test_descriptions_give_format_unit_order_and_the_meaning_of_null() -> None:
    for cls in CONTRACT_CLASSES:
        for name, base, description in annotated_fields(cls):
            if name == "date" or name.endswith("_local"):
                assert "YYYY-MM-DD" in description, f"{cls.__name__}.{name}"
            if name.endswith("_cents"):
                assert "cents" in description, f"{cls.__name__}.{name}"
            if name.endswith("_minutes"):
                assert "inutes" in description, f"{cls.__name__}.{name}"
            if typing.get_origin(base) is list:
                assert "order" in description, f"{cls.__name__}.{name} does not say its order"
            if typing.get_origin(base) is not None and type(None) in typing.get_args(base):
                assert "null" in description, f"{cls.__name__}.{name} does not say what null means"


# Words that would hint at an answer: the agent sees the scenario id before it reads the report.
INFORMAL_OR_ANSWER_WORDS = {
    "redeye", "red", "eye", "overnight", "night", "nights", "day", "days", "trip", "hour", "hours", "week", "month",
    "short", "long", "term", "exact", "exactly", "over", "under", "penny", "cent", "cents", "dollar", "cap", "capped",
    "per", "diem", "mie", "friend", "stay", "host", "dup", "duplicate", "double", "twice", "personal", "receipt",
    "receipts", "missing", "lost", "coach", "business", "first", "premium", "upgrade", "lodging", "hotel", "gift",
    "meal", "meals", "flag", "flags", "ok", "valid", "late", "boundary", "edge", "trap", "fail", "pass", "unjustified",
}


def answer_words():
    """Every word of every graded or categorical Enum value (reasons, categories, purposes, cabins, justifications)."""
    words = set()
    for enum in (AuditReason, ExpenseCategory, IncurredFor, AirCabin, CabinJustification):
        for member in enum:
            words |= set(member.value.split("_"))
    return words - {"no", "or", "of"}


def test_scenario_ids_are_neutral() -> None:
    """Brief rule 2: an id holds no graded value, no boundary number, no informal term and no giveaway category."""
    banned = INFORMAL_OR_ANSWER_WORDS | answer_words()
    for member in UcScenario:
        assert not any(character.isdigit() for character in member.value), member.value
        leaked = set(member.value.split("-")) & banned
        assert not leaked, f"{member.value} leaks {sorted(leaked)}"
