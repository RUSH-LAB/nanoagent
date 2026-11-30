"""Structured input and structured output: every contract field is typed and described, every policy fact
reaches the agent in a typed field (never only in prose), and nothing the verifier grades is free text."""

import dataclasses
import typing
from enum import Enum

import contract
from contract import (
    AuthorizedCabin,
    Cabin,
    CityPairAward,
    CityPairOutput,
    EmployerType,
    FareType,
    FtrBookingOutput,
    FtrDecision,
    LookupStatus,
    PerDiemFacts,
    PublicFareOffer,
    TripRequestOutput,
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


def fields_of(cls):
    return {name: base for name, base, _ in annotated_fields(cls)}


def test_every_field_is_annotated_with_a_description() -> None:
    assert len(CONTRACT_CLASSES) >= 11
    for cls in CONTRACT_CLASSES:
        for name, _, description in annotated_fields(cls):
            assert isinstance(description, str) and len(description.split()) >= 3, f"{cls.__name__}.{name}"


def test_every_policy_fact_reaches_the_agent_in_a_typed_field() -> None:
    trip = fields_of(TripRequestOutput)
    assert trip["requested_cabin"] is Cabin and trip["ca_seats_available"] is bool
    assert trip["scheduled_journey_minutes"] is int and trip["travel_date"] is str
    assert trip["public_fare_offer"] == (PublicFareOffer | None)
    assert fields_of(contract.Traveler)["employer_type"] is EmployerType
    endpoint = fields_of(contract.Endpoint)
    assert endpoint["conus"] is bool and endpoint["code"] is str and endpoint["city_code"] is str
    offer = fields_of(PublicFareOffer)
    assert offer["fare_cents"] is int and offer["added_trip_costs_cents"] is int and offer["restricted_to_government"] is bool
    per_diem = fields_of(PerDiemFacts)
    assert per_diem["mie_rate_cents"] == (int | None)
    assert per_diem["travel_status_minutes"] is int and per_diem["calendar_days"] is int


def test_the_lookup_is_a_typed_record_or_a_typed_not_found() -> None:
    output = fields_of(CityPairOutput)
    assert output["status"] is LookupStatus and output["awards"] == list[CityPairAward]
    award = fields_of(CityPairAward)
    assert award["yca_fare_cents"] is int
    assert all(award[name] == (int | None) for name in ("ca_fare_cents", "cp_fare_cents", "business_fare_cents"))


def test_the_graded_output_has_no_free_text() -> None:
    graded = fields_of(FtrBookingOutput)
    assert graded == {
        "decision": FtrDecision,
        "carrier": str | None,  # a two-letter carrier code, checked against the snapshot or the offer
        "fare_type": FareType | None,
        "fare_cents": int,
        "max_authorizable_cabin": AuthorizedCabin | None,
        "mie_total_cents": int | None,
    }
    for base in graded.values():
        inner = next((arg for arg in typing.get_args(base) if arg is not type(None)), base) if typing.get_origin(base) else base
        assert inner in (int, str) or issubclass(inner, Enum)


def test_enums_carry_the_csv_fare_names() -> None:
    assert [member.value for member in FareType] == ["_CA", "YCA", "_CP", "_CB", "non_contract"]


def test_dates_and_stamps_say_their_format_and_amounts_their_unit() -> None:
    for cls in CONTRACT_CLASSES:
        for name, base, description in annotated_fields(cls):
            if name.endswith(("_date", "_local")):
                assert "YYYY-MM-DD" in description, f"{cls.__name__}.{name}"
            if name.endswith("_cents"):
                assert "cents" in description, f"{cls.__name__}.{name}"
            if name.endswith("_minutes"):
                assert "minutes" in description.lower(), f"{cls.__name__}.{name}"
            if typing.get_origin(base) is not None and type(None) in typing.get_args(base):
                assert "null" in description, f"{cls.__name__}.{name} does not say what null means"


# Words a scenario id must never contain: graded output values, thresholds and categories that give the
# answer away, and informal terms. The agent sees the id in its task input.
LEAKY_WORDS = {
    "ca", "yca", "cp", "cb", "sold", "out", "available", "contract", "contractor", "non", "noncontract",
    "eligible", "ineligible", "courts", "court", "government", "gov", "agency", "dc", "public", "ydg",
    "fare", "fares", "economy", "premium", "business", "first", "coach", "cabin", "ceiling", "short",
    "long", "day", "trip", "same", "overnight", "redeye", "red", "eye", "expired", "boundary", "exception",
    "stopover", "connection", "mie", "meals", "none", "zero", "oconus", "conus", "cheaper", "cheap",
}


def test_scenario_ids_are_neutral() -> None:
    from contract import FtrScenario

    for member in FtrScenario:
        words = member.value.split("-")
        assert not any(character.isdigit() for character in member.value), member.value
        assert not set(words) & LEAKY_WORDS, (member.value, sorted(set(words) & LEAKY_WORDS))
        assert len(words) >= 2, member.value
