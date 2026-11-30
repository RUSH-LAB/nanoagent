"""Structured input and structured output: every contract field is typed and described, every policy fact
reaches the agent in a typed field (never only in prose), lists say their order, nullable fields say what
null means, and nothing the verifier grades is free text (ids are checked against the fixtures)."""

import dataclasses
import typing
from enum import Enum

import contract
from contract import (
    BusinessUnit,
    Cabin,
    DelegationMember,
    DelegationOutput,
    EntitledCabin,
    FundingRestriction,
    Grade,
    ItinerariesOutput,
    Itinerary,
    Person,
    Segment,
    SeniorRole,
    TravelerEntitlement,
    TripPurpose,
    TripRequestOutput,
    UpgradeApprover,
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
    assert len(CONTRACT_CLASSES) >= 11
    for cls in CONTRACT_CLASSES:
        for name, _, description in annotated_fields(cls):
            assert isinstance(description, str) and len(description.split()) >= 3, f"{cls.__name__}.{name}"


def test_every_policy_fact_reaches_the_agent_in_a_typed_field() -> None:
    member, person, unit = types_of(DelegationMember), types_of(Person), types_of(BusinessUnit)
    segment, itinerary, request = types_of(Segment), types_of(Itinerary), types_of(TripRequestOutput)
    assert member["trip_purpose"] is TripPurpose and member["requested_cabin"] is Cabin  # s. 5.2.2, C5
    assert member["itinerary_id"] is str and member["traveler_id"] is str
    assert person["senior_role"] is SeniorRole and person["grade"] is Grade  # s. 5.2.6, C4
    assert "manager_grade_or_above" not in person  # C7's Manager test is inferred from the grade ladder, never given
    assert person["reports_to"] == (str | None)  # s. 4.1.2, C7
    assert [member.value for member in Grade] == [
        "president", "vice_president", "director_general", "director", "manager", "senior_professional", "professional", "associate"
    ]  # the ladder C7 states, highest first
    assert person["business_unit"] is str and unit["head_id"] is str and unit["budget_holder_id"] is str  # s. 4.1.1, 4.1.6
    assert segment["in_air_minutes"] is int  # C1
    assert itinerary["layover_minutes"] == list[int] and itinerary["total_elapsed_minutes"] is int  # never counted, C1
    assert itinerary["economy_fare_cents"] is int and itinerary["business_fare_cents"] is int  # C11, int cents
    assert itinerary["first_fare_cents"] == (int | None)  # null when no first class is sold
    assert request["planning_unit"] is str and request["request_date"] is str  # YYYY-MM-DD, stated in the description
    assert request["travelers"] == list[DelegationMember]
    assert request["people"] == list[Person] and request["units"] == list[BusinessUnit]
    assert types_of(ItinerariesOutput)["itineraries"] == list[Itinerary]
    assert [member.value for member in Cabin] == ["economy", "business", "first"]  # the ladder, lowest first (C5)
    assert {member.value for member in EntitledCabin} == {"economy", "business"}  # no one is entitled to first (C3)


def test_the_graded_output_has_no_free_text() -> None:
    ids = {"traveler_id": str, "pre_trip_approver_id": str, "budget_holder_approver_id": str | None}
    for name, base, _ in annotated_fields(TravelerEntitlement):
        if name in ids:
            assert base == ids[name]  # person ids, checked against the org chart
            continue
        inner = next((arg for arg in typing.get_args(base) if arg is not type(None)), base) if typing.get_origin(base) else base
        assert inner in (int, bool) or (isinstance(inner, type) and issubclass(inner, Enum)), f"{name}: {base}"
    assert types_of(TravelerEntitlement)["upgrade_approver_role"] == (UpgradeApprover | None)
    assert types_of(TravelerEntitlement)["funding_restriction"] == (FundingRestriction | None)
    assert types_of(TravelerEntitlement)["cost_differential_cents"] == (int | None)  # a magnitude in int cents, C11
    assert types_of(DelegationOutput)["travelers"] == list[TravelerEntitlement]


def test_descriptions_give_format_unit_order_and_the_meaning_of_null() -> None:
    for cls in CONTRACT_CLASSES:
        for name, base, description in annotated_fields(cls):
            if name.endswith(("_date", "_local", "_utc")):
                assert "YYYY-MM-DD" in description, f"{cls.__name__}.{name}"
            if name.endswith("_minutes"):
                assert "minutes" in description, f"{cls.__name__}.{name}"
            if name.endswith("_cents"):
                assert "cents" in description, f"{cls.__name__}.{name}"
            if typing.get_origin(base) is list:
                assert "order" in description or "sorted" in description, f"{cls.__name__}.{name} does not say its order"
            if typing.get_origin(base) is not None and type(None) in typing.get_args(base):
                assert "null" in description, f"{cls.__name__}.{name} does not say what null means"
