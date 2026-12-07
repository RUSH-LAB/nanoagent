"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class TravellerType(Enum):
    EMPLOYEE = "EMPLOYEE"
    NON_EMPLOYEE = "NON_EMPLOYEE"
    CONSULTANT = "CONSULTANT"


class DateMode(Enum):
    FIXED = "FIXED"
    FLEXIBLE = "FLEXIBLE"


class Cabin(Enum):
    ECONOMY = "ECONOMY"
    BUSINESS = "BUSINESS"
    FIRST = "FIRST"


class Operator(Enum):
    COMMERCIAL = "COMMERCIAL"
    CHARTER = "CHARTER"


class Refusal(Enum):
    NONE = "NONE"
    CONSULTANT = "CONSULTANT"
    NO_COMPLIANT_FLIGHT = "NO_COMPLIANT_FLIGHT"


CODE = "An IATA airport code, e.g. JFK"


@dataclass
class Airport:
    code: Annotated[str, CODE]
    name: Annotated[str, "The airport's name"]
    city: Annotated[str, "The city it serves"]
    country: Annotated[str, "Its ISO 3166 country code, e.g. US"]
    continent: Annotated[str, "Its continent code: NA, SA, EU, AF, AS or OC"]


@dataclass
class Trip:
    traveller_name: Annotated[str, "The traveller's name"]
    traveller_type: Annotated[TravellerType, "Who travels: an employee, a non-employee or a consultant"]
    origin: Annotated[Airport, "The airport the trip leaves from"]
    destination: Annotated[Airport, "The airport the trip goes to"]
    booking_date: Annotated[str, "Today, the day the flight is booked, YYYY-MM-DD (UTC)"]
    date_mode: Annotated[DateMode, "FIXED: depart on date_from; FLEXIBLE: depart any day from date_from to date_to"]
    date_from: Annotated[str, "The first allowed departure day, YYYY-MM-DD (local date at the origin airport)"]
    date_to: Annotated[
        str, "The last allowed departure day, YYYY-MM-DD (local date at the origin airport; date_from when FIXED)"
    ]
    wants_business: Annotated[bool, "Whether the traveller asks for business class"]
    wants_checked_bag: Annotated[bool, "Whether the traveller checks one bag"]
