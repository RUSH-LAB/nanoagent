"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class Decision(Enum):
    BOOK = "BOOK"
    REFUSE = "REFUSE"
    FLAG_FOR_APPROVAL = "FLAG_FOR_APPROVAL"


class Cabin(Enum):
    ECONOMY = "ECONOMY"
    PREMIUM_ECONOMY = "PREMIUM_ECONOMY"
    BUSINESS = "BUSINESS"
    FIRST = "FIRST"
    NONE = "NONE"


class ReasonCode(Enum):
    """Why the decision was made. The list is shared by every handbook plugin, so it also holds reasons
    that a given handbook never uses."""

    LOWEST_FARE = "LOWEST_FARE"
    UPGRADE_NOT_ELIGIBLE = "UPGRADE_NOT_ELIGIBLE"
    CLIENT_REIMBURSABLE = "CLIENT_REIMBURSABLE"
    UPGRADE_WITHIN_FARE_MARGIN = "UPGRADE_WITHIN_FARE_MARGIN"
    MEDICAL_NEED = "MEDICAL_NEED"
    COST_SAVINGS = "COST_SAVINGS"
    NO_ECONOMY_SEATS_URGENT = "NO_ECONOMY_SEATS_URGENT"
    TRAVELER_PAYS_UPGRADE = "TRAVELER_PAYS_UPGRADE"
    LONG_FLIGHT_APPROVED = "LONG_FLIGHT_APPROVED"
    LONG_FLIGHT_CONDITION_NOT_MET = "LONG_FLIGHT_CONDITION_NOT_MET"
    PREMIUM_ECONOMY_ALLOWED = "PREMIUM_ECONOMY_ALLOWED"
    UPGRADE_COST_NOT_NOMINAL = "UPGRADE_COST_NOT_NOMINAL"
    ALTERNATE_ROUTE_WITHIN_MARGIN = "ALTERNATE_ROUTE_WITHIN_MARGIN"
    ALTERNATE_ROUTE_TOO_EXPENSIVE = "ALTERNATE_ROUTE_TOO_EXPENSIVE"
    LOYALTY_PROGRAM_PREFERENCE = "LOYALTY_PROGRAM_PREFERENCE"
    COMPANION_NOT_COVERED = "COMPANION_NOT_COVERED"
    PERSONAL_TRAVEL_NOT_COVERED = "PERSONAL_TRAVEL_NOT_COVERED"
    OUTSIDE_POLICY_SCOPE = "OUTSIDE_POLICY_SCOPE"
    NO_COMPLIANT_OFFER = "NO_COMPLIANT_OFFER"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    UNCLEAR_POLICY_TEXT = "UNCLEAR_POLICY_TEXT"
    ADVANCE_PURCHASE_TOO_LATE = "ADVANCE_PURCHASE_TOO_LATE"
    DISTANCE_BELOW_MINIMUM = "DISTANCE_BELOW_MINIMUM"
    DRIVING_EXPECTED = "DRIVING_EXPECTED"
    RAIL_PREFERRED = "RAIL_PREFERRED"
    REFUNDABLE_FARE_NOT_ALLOWED = "REFUNDABLE_FARE_NOT_ALLOWED"
    PREFERRED_CARRIER_REQUIRED = "PREFERRED_CARRIER_REQUIRED"
    CONNECTION_TOO_LONG = "CONNECTION_TOO_LONG"
    OVERNIGHT_STOP_REQUIRED = "OVERNIGHT_STOP_REQUIRED"
    NATIONAL_CARRIER_REQUIRED = "NATIONAL_CARRIER_REQUIRED"
    SENIOR_ROLE_ENTITLEMENT = "SENIOR_ROLE_ENTITLEMENT"
    INTERNATIONAL_LONG_FLIGHT = "INTERNATIONAL_LONG_FLIGHT"
    TRAVELLER_LIMIT_PER_FLIGHT = "TRAVELLER_LIMIT_PER_FLIGHT"
    # HANDBOOK-SPECIFIC reason codes go below this line; keep every shared one above.
    COACH_ONLY = "COACH_ONLY"
    UPGRADE_AT_NO_COST = "UPGRADE_AT_NO_COST"
    UPGRADE_ADDS_COST = "UPGRADE_ADDS_COST"
    CONTRACTUAL_AGREEMENT = "CONTRACTUAL_AGREEMENT"
    TRAVEL_OFFICE_APPROVAL = "TRAVEL_OFFICE_APPROVAL"
    PERSONAL_LEG_SELF_PAID = "PERSONAL_LEG_SELF_PAID"
    SELF_APPROVAL_NOT_ALLOWED = "SELF_APPROVAL_NOT_ALLOWED"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    WEEKEND_TRAVEL_HOME = "WEEKEND_TRAVEL_HOME"
    WEEKEND_TRIP_NOT_EARNED = "WEEKEND_TRIP_NOT_EARNED"
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"


class TripType(Enum):
    ONE_WAY = "ONE_WAY"
    ROUND_TRIP = "ROUND_TRIP"


CODE = "An IATA airport code, e.g. JFK"


@dataclass
class Airport(Output):
    code: Annotated[str, CODE]
    name: Annotated[str, "The airport's name"]
    city: Annotated[str, "The city it serves"]
    country: Annotated[str, "Its country, as an ISO code"]


@dataclass
class Segment(Output):
    flight_number: Annotated[str, "The airline's flight number, e.g. BA 117"]
    origin: Annotated[str, CODE]
    destination: Annotated[str, CODE]
    depart_local: Annotated[str, "When it leaves: YYYY-MM-DD HH:MM, local time at that airport"]
    arrive_local: Annotated[str, "When it lands: YYYY-MM-DD HH:MM, local time at that airport"]
    depart_utc: Annotated[str, "When it leaves: YYYY-MM-DD HH:MM, UTC"]
    arrive_utc: Annotated[str, "When it lands: YYYY-MM-DD HH:MM, UTC"]
    scheduled_minutes: Annotated[int, "Its scheduled time from departure to arrival, in minutes"]


@dataclass
class Offer(Output):
    offer_id: Annotated[str, "The offer's id, to submit when booking or holding it"]
    carrier: Annotated[str, "The airline"]
    trip_type: Annotated[TripType, "ONE_WAY, or ROUND_TRIP when the fare covers the flights out and back"]
    cabin: Annotated[Cabin, "The cabin sold on every flight of the offer"]
    fare_cents: Annotated[int, "The whole fare for one passenger, in cents of the search's currency"]
    seats_available: Annotated[bool, "False when this cabin is sold out on these flights: it is listed but cannot be bought"]
    refundable: Annotated[bool, "Whether the fare can be refunded or changed without a fee"]
    stops: Annotated[int, "Connections on the way out; zero for a nonstop"]
    segments: Annotated[list[Segment], "The flights out, in order"]
    layover_minutes: Annotated[list[int], "Minutes on the ground between consecutive flights out"]
    stopover_nights: Annotated[list[bool], "Per connection out: true when it is a ticketed stopover with a hotel night booked"]
    flying_minutes: Annotated[int, "The flights' scheduled minutes out added together, ground time left out"]
    elapsed_minutes: Annotated[int, "Minutes from the first departure out to the last arrival, ground time included"]
    return_segments: Annotated[list[Segment], "For a round trip, the flights back, in order; empty otherwise"]
    return_layover_minutes: Annotated[list[int], "Minutes on the ground between consecutive flights back"]
    return_stopover_nights: Annotated[list[bool], "Per connection back: true for a ticketed stopover with a hotel night"]
    return_flying_minutes: Annotated[int, "The flights' scheduled minutes back added together; zero one way"]
    return_elapsed_minutes: Annotated[int, "Minutes from the first departure back to the last arrival; zero one way"]


class Scenario(Enum):
    AMBER_LARCH = "amber-larch"
    BIRCH_QUOIN = "birch-quoin"
    CEDAR_PLUME = "cedar-plume"
    DAHLIA_FEN = "dahlia-fen"
    EMBER_SILL = "ember-sill"
    FLINT_HARROW = "flint-harrow"
    GORSE_THIMBLE = "gorse-thimble"
    HERON_CALYX = "heron-calyx"
    IRIS_MORTAR = "iris-mortar"
    JUNIPER_WOLD = "juniper-wold"
    KELP_ORRERY = "kelp-orrery"
    LINDEN_QUAY = "linden-quay"
    MAPLE_TOR = "maple-tor"
    NUTMEG_SPIRE = "nutmeg-spire"
    ORIEL_SUMAC = "oriel-sumac"
    PEBBLE_ROWAN = "pebble-rowan"
    QUILL_BASIN = "quill-basin"
    RUSSET_IVY = "russet-ivy"
    SAFFRON_TALLOW = "saffron-tallow"
    SORREL_BRINE = "sorrel-brine"
    THYME_LEDGER = "thyme-ledger"
    UMBER_VETCH = "umber-vetch"
    VELLUM_CREST = "vellum-crest"
    WICKER_MOSS = "wicker-moss"


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    SUPERIOR = "SUPERIOR"
    DEPARTMENT_CHAIR = "DEPARTMENT_CHAIR"
    DEAN = "DEAN"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    TRAVEL_DEPARTMENT = "TRAVEL_DEPARTMENT"
    PROVOST = "PROVOST"
    CONTROLLER = "CONTROLLER"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    RISK_MANAGER = "RISK_MANAGER"


class Clause(Enum):
    """The handbook's sections, by heading."""

    INTRODUCTION = "INTRODUCTION"
    PROTRAV = "PROTRAV"
    FORMS = "FORMS"
    BEFORE_THE_TRIP = "BEFORE_THE_TRIP"
    AIRFARE = "AIRFARE"
    CLASS_OF_SERVICE = "CLASS_OF_SERVICE"
    AIRLINE_DISCOUNTS = "AIRLINE_DISCOUNTS"
    PREFERRED_AGENCIES = "PREFERRED_AGENCIES"
    AIRFARE_PAYMENT = "AIRFARE_PAYMENT"
    HOTEL_DEPOSITS = "HOTEL_DEPOSITS"
    CONFERENCE_REGISTRATION = "CONFERENCE_REGISTRATION"
    CASH_ADVANCES = "CASH_ADVANCES"
    DURING_THE_TRIP = "DURING_THE_TRIP"
    MILEAGE = "MILEAGE"
    LOCAL_MILEAGE = "LOCAL_MILEAGE"
    RENTAL_CARS = "RENTAL_CARS"
    HOTELS = "HOTELS"
    MEAL_GUIDELINES = "MEAL_GUIDELINES"
    NON_ALLOWABLE = "NON_ALLOWABLE"
    PROCUREMENT_CARD = "PROCUREMENT_CARD"
    FOREIGN_TRAVEL = "FOREIGN_TRAVEL"
    APPROVER_RESPONSIBILITY = "APPROVER_RESPONSIBILITY"
    TRAVEL_OFFICE_DIRECTORY = "TRAVEL_OFFICE_DIRECTORY"


class SignOffSubject(Enum):
    TRIP = "TRIP"
    CABIN = "CABIN"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The signer's role"]
    name: Annotated[str, "The signer's name"]
    subject: Annotated[SignOffSubject, "What it is for: the trip itself in the University's workflow, or a seat above coach"]
    covers: Annotated[str, "What the sign-off says, in plain words"]
    given: Annotated[bool, "True when it was given before today; false when it has been asked for and is still awaited"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their position at the University"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where the ticket asked for goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    business_destination: Annotated[Airport, "The airport for the place where the trip's University business is done"]
    business_dates: Annotated[str, "The days of the University business itself, YYYY-MM-DD to YYYY-MM-DD"]
    personal_plans: Annotated[str, "Anything the traveller does for themselves on this trip, in plain words; empty when nothing"]
    must_arrive_by: Annotated[
        str, "The latest landing at the destination, YYYY-MM-DD HH:MM local there, that still reaches the business on time; empty when the business starts the next day or later"
    ]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    requested_airline: Annotated[str, "The airline the traveller asks for, as search_flights names airlines; empty when none"]
    upgrade_plan: Annotated[str, "How the traveller means to move up a cabin on the ticket booked using their own points or money; empty when they do not"]
    medical_documentation: Annotated[str, "A physician's note on file about the traveller's seating, in plain words; empty when none"]
    travel_agreement: Annotated[str, "What a signed agreement for this trip, such as one for a talk, says about the traveller's flight; empty when none"]
    sign_offs: Annotated[list[SignOff], "Sign-offs for this trip, given or still awaited"]
