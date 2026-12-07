"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class FamilyStatus(Enum):
    SINGLE = "SINGLE"
    UNACCOMPANIED = "UNACCOMPANIED"
    ACCOMPANIED = "ACCOMPANIED"


class Cabin(Enum):
    ECONOMY = "ECONOMY"
    BUSINESS = "BUSINESS"
    FIRST = "FIRST"


class TicketType(Enum):
    ROUND_TRIP = "ROUND_TRIP"
    TWO_ONE_WAYS = "TWO_ONE_WAYS"


class Refusal(Enum):
    NONE = "NONE"
    NOT_A_TDA = "NOT_A_TDA"
    NO_DUPLICATE_HOUSING = "NO_DUPLICATE_HOUSING"
    ACCOMPANIED = "ACCOMPANIED"
    NO_MANAGER_APPROVAL = "NO_MANAGER_APPROVAL"
    UNDER_400_MILES = "UNDER_400_MILES"
    OUTSIDE_ASSIGNMENT = "OUTSIDE_ASSIGNMENT"
    TOO_SOON = "TOO_SOON"
    UNDER_14_DAYS_ADVANCE = "UNDER_14_DAYS_ADVANCE"
    NO_COMPLIANT_FLIGHT = "NO_COMPLIANT_FLIGHT"


TIME = "A UTC time, YYYY-MM-DD HH:MM"


CODE = "An IATA airport code, e.g. IAH"


@dataclass
class Airport(Output):
    code: Annotated[str, CODE]
    name: Annotated[str, "The airport's name"]
    city: Annotated[str, "The city it serves"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "The traveller's name"]
    tda: Annotated[Airport, "The airport at the temporary assignment location, where the visit starts and ends"]
    home: Annotated[Airport, "The airport at the traveller's primary residence"]
    assignment_start: Annotated[str, "The assignment's first day, YYYY-MM-DD"]
    assignment_end: Annotated[str, "The assignment's last day, YYYY-MM-DD"]
    assignment_days: Annotated[int, "The assignment's length in days, first and last day included"]
    family_status: Annotated[FamilyStatus, "SINGLE, UNACCOMPANIED or ACCOMPANIED"]
    duplicate_housing_obligation: Annotated[bool, "Whether the traveller still keeps their primary residence"]
    manager_approved: Annotated[bool, "Whether the traveller's manager approved this home visit"]
    last_home_visit: Annotated[str, "The day the last home visit left, YYYY-MM-DD; empty when there was none"]
    days_since_previous_visit: Annotated[
        int, "Days from the last home visit (the assignment start when there was none) to outbound_date"
    ]
    outbound_date: Annotated[str, "The day to fly home, YYYY-MM-DD, the local date at the tda airport"]
    return_date: Annotated[str, "The day to fly back to the assignment, YYYY-MM-DD, the local date at the home airport"]
    booking_date: Annotated[str, "Today, the day the flight is booked, YYYY-MM-DD (UTC)"]
    days_before_departure: Annotated[int, "Days from booking_date to outbound_date (the local departure date)"]
    estimated_driving_miles: Annotated[
        int, "The estimated driving distance between the two locations: great-circle miles between the airports x 1.2"
    ]


@dataclass
class Segment(Output):
    origin: Annotated[str, CODE]
    destination: Annotated[str, CODE]
    flight_number: Annotated[str, "The airline's flight number, e.g. UA 1482"]
    depart: Annotated[str, TIME]
    arrive: Annotated[str, TIME]
    depart_local: Annotated[str, "When it leaves, YYYY-MM-DD HH:MM local time at its origin airport"]
    air_minutes: Annotated[int, "Minutes in the air"]


@dataclass
class Offer(Output):
    offer_id: Annotated[str, "The offer's id: its outbound and return dates and number, e.g. 20261204-20261207-03"]
    carrier: Annotated[str, "The airline, or both airlines of two one-way tickets"]
    ticket: Annotated[TicketType, "ROUND_TRIP: one round-trip ticket; TWO_ONE_WAYS: two separate one-way tickets"]
    cabin: Annotated[Cabin, "The cabin class, both ways"]
    refundable: Annotated[bool, "Whether the fare is refundable"]
    fare_cents: Annotated[int, "The total fare for both directions, in cents"]
    outbound: Annotated[list[Segment], "The flights home, in order"]
    inbound: Annotated[list[Segment], "The flights back to the assignment, in order"]
