"""Structured input and structured output: every contract field is typed and described, every policy fact
reaches the agent in a typed field (never only in prose), and nothing the verifier grades is free text."""

import dataclasses
import typing
from enum import Enum

import contract
from contract import BasePoint, Cabin, Funding, RequestedExtra, TripRequestOutput, VtBookingOutput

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


def test_every_field_is_annotated_with_a_description() -> None:
    assert len(CONTRACT_CLASSES) >= 9
    for cls in CONTRACT_CLASSES:
        for name, _, description in annotated_fields(cls):
            assert isinstance(description, str) and len(description.split()) >= 3, f"{cls.__name__}.{name}"


def test_every_policy_fact_reaches_the_agent_in_a_typed_field() -> None:
    fields = {name: base for name, base, _ in annotated_fields(TripRequestOutput)}
    traveler = {name: base for name, base, _ in annotated_fields(contract.Traveler)}
    airport = {name: base for name, base, _ in annotated_fields(contract.Airport)}
    assert fields["requested_cabin"] is Cabin and fields["funding"] is Funding
    assert fields["requested_extras"] == list[RequestedExtra]
    assert fields["personal_days"] is int and fields["checked_bags"] is int
    assert fields["business_only_fare_cents"] == (int | None)
    assert fields["booking_date"] is str and fields["departure_date"] is str  # YYYY-MM-DD, stated in the descriptions
    assert fields["meeting_start_utc"] == (str | None)
    assert traveler["base_point"] is BasePoint
    assert airport["continental_us"] is bool


def test_the_graded_output_has_no_free_text() -> None:
    for name, base, _ in annotated_fields(VtBookingOutput):
        if name == "itinerary_id":
            assert base == (str | None)  # an inventory id, checked against the fixtures
            continue
        inner = (
            next((arg for arg in typing.get_args(base) if arg is not type(None)), base)
            if typing.get_origin(base)
            else base
        )
        inner = typing.get_args(inner)[0] if typing.get_origin(inner) is list else inner
        assert inner is int or (isinstance(inner, type) and issubclass(inner, Enum)), f"{name}: {base}"


def test_dates_and_stamps_say_their_format_and_amounts_their_unit() -> None:
    for cls in CONTRACT_CLASSES:
        for name, _, description in annotated_fields(cls):
            if name.endswith(("_date", "_local", "_utc")):
                assert "YYYY-MM-DD" in description, f"{cls.__name__}.{name}"
            if name.endswith("_cents"):
                assert "cents" in description, f"{cls.__name__}.{name}"
            if name.endswith("_minutes"):
                assert "minutes" in description, f"{cls.__name__}.{name}"
            if typing.get_origin(_) is not None and type(None) in typing.get_args(_):
                assert "null" in description, f"{cls.__name__}.{name} does not say what null means"
