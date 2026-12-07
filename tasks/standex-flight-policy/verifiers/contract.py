"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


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
    COMPANION_TRAVEL_AUTHORIZED = "COMPANION_TRAVEL_AUTHORIZED"
    POLICY_EXCEPTION_APPROVED = "POLICY_EXCEPTION_APPROVED"
    TICKET_TOTAL_APPROVED = "TICKET_TOTAL_APPROVED"
    FLEXIBLE_FARE_JUSTIFIED = "FLEXIBLE_FARE_JUSTIFIED"
    CHOSEN_AIRLINE_AT_LOWEST_FARE = "CHOSEN_AIRLINE_AT_LOWEST_FARE"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    WEEKEND_TRAVEL_HOME = "WEEKEND_TRAVEL_HOME"
    WEEKEND_TRIP_NOT_EARNED = "WEEKEND_TRIP_NOT_EARNED"
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"


class TripType(Enum):
    ONE_WAY = "ONE_WAY"
    ROUND_TRIP = "ROUND_TRIP"


CODE = "An IATA airport code, e.g. JFK"


@dataclass
class Airport:
    code: Annotated[str, CODE]
    name: Annotated[str, "The airport's name"]
    city: Annotated[str, "The city it serves"]
    country: Annotated[str, "Its country, as an ISO code"]


@dataclass
class Segment:
    flight_number: Annotated[str, "The airline's flight number, e.g. BA 117"]
    origin: Annotated[str, CODE]
    destination: Annotated[str, CODE]
    depart_local: Annotated[str, "When it leaves: YYYY-MM-DD HH:MM, local time at that airport"]
    arrive_local: Annotated[str, "When it lands: YYYY-MM-DD HH:MM, local time at that airport"]
    depart_utc: Annotated[str, "When it leaves: YYYY-MM-DD HH:MM, UTC"]
    arrive_utc: Annotated[str, "When it lands: YYYY-MM-DD HH:MM, UTC"]
    scheduled_minutes: Annotated[int, "Its scheduled time from departure to arrival, in minutes"]


@dataclass
class Offer:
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
    ALDER_QUINCE = "alder-quince"
    BIRCH_TALLOW = "birch-tallow"
    CINDER_MOTH = "cinder-moth"
    DAHLIA_QUARRY = "dahlia-quarry"
    ELM_VESPER = "elm-vesper"
    FERN_COBBLE = "fern-cobble"
    GORSE_LUMEN = "gorse-lumen"
    HEMLOCK_TIDE = "hemlock-tide"
    IVY_SORREL = "ivy-sorrel"
    JUNIPER_FLINT = "juniper-flint"
    KILN_MEADOW = "kiln-meadow"
    LARCH_PEWTER = "larch-pewter"
    MAPLE_ONYX = "maple-onyx"
    NETTLE_BRINE = "nettle-brine"
    OAK_SAFFRON = "oak-saffron"
    OCHRE_PINION = "ochre-pinion"
    POPLAR_WICK = "poplar-wick"
    QUINCE_EMBER = "quince-ember"
    ROWAN_SLATE = "rowan-slate"
    SAGE_TUNDRA = "sage-tundra"
    THISTLE_AMBER = "thistle-amber"
    UMBER_WISP = "umber-wisp"
    VETCH_HARBOR = "vetch-harbor"
    WILLOW_GALE = "willow-gale"


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    SUPERVISOR = "SUPERVISOR"
    MANAGER = "MANAGER"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
    GROUP_PRESIDENT = "GROUP_PRESIDENT"
    GROUP_VP_FINANCE = "GROUP_VP_FINANCE"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    CHIEF_ADMINISTRATIVE_OFFICER = "CHIEF_ADMINISTRATIVE_OFFICER"
    DIRECTOR_INTERNAL_AUDIT = "DIRECTOR_INTERNAL_AUDIT"
    DIRECTOR_RISK_MANAGEMENT = "DIRECTOR_RISK_MANAGEMENT"
    TRAVEL_AGENCY = "TRAVEL_AGENCY"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    CHIEF_EXECUTIVE = "CHIEF_EXECUTIVE"
    HUMAN_RESOURCES = "HUMAN_RESOURCES"


class Clause(Enum):
    """The handbook's sections, by heading."""

    PURPOSE = "PURPOSE"
    SCOPE_OF_POLICY = "SCOPE_OF_POLICY"
    POLICY_PRINCIPLES = "POLICY_PRINCIPLES"
    RESPONSIBILITIES = "RESPONSIBILITIES"
    ENFORCEMENT = "ENFORCEMENT"
    TRANSPORTATION_EXPENSES = "TRANSPORTATION_EXPENSES"
    TRAVEL_MANAGEMENT = "TRAVEL_MANAGEMENT"
    AIRLINE_TRAVEL = "AIRLINE_TRAVEL"
    INTERNATIONAL_TRAVEL = "INTERNATIONAL_TRAVEL"
    TRAVEL_SAVINGS_INCENTIVE = "TRAVEL_SAVINGS_INCENTIVE"
    ONLINE_BOOKING = "ONLINE_BOOKING"
    EXCESS_LUGGAGE = "EXCESS_LUGGAGE"
    AIR_UPGRADES = "AIR_UPGRADES"
    INFLIGHT_INTERNET = "INFLIGHT_INTERNET"
    UNUSED_TICKETS = "UNUSED_TICKETS"
    LOYALTY_PROGRAMS = "LOYALTY_PROGRAMS"
    RENTAL_CARS = "RENTAL_CARS"
    TRAIN = "TRAIN"
    SPOUSE_COMPANION = "SPOUSE_COMPANION"
    CORPORATE_CREDIT_CARD = "CORPORATE_CREDIT_CARD"
    AUTHORIZED_USAGE = "AUTHORIZED_USAGE"
    CASH_ADVANCE = "CASH_ADVANCE"
    NON_REIMBURSABLE = "NON_REIMBURSABLE"
    SAFETY_TIPS = "SAFETY_TIPS"
    EXCEPTIONS = "EXCEPTIONS"


class Passenger(Enum):
    EMPLOYEE = "EMPLOYEE"
    SPOUSE_OR_COMPANION = "SPOUSE_OR_COMPANION"
    JOB_CANDIDATE = "JOB_CANDIDATE"
    CONTRACTOR = "CONTRACTOR"


class Purpose(Enum):
    CUSTOMER_VISIT = "CUSTOMER_VISIT"
    CONFERENCE = "CONFERENCE"
    INTERNAL_MEETING = "INTERNAL_MEETING"
    TRAINING = "TRAINING"
    PROJECT_WORK = "PROJECT_WORK"
    CLIENT_EVENT = "CLIENT_EVENT"
    PERSONAL = "PERSONAL"


class SignOffSubject(Enum):
    TICKET_PURCHASE = "TICKET_PURCHASE"
    POLICY_EXCEPTION = "POLICY_EXCEPTION"
    COMPANION_TRAVEL = "COMPANION_TRAVEL"
    SHORT_NOTICE = "SHORT_NOTICE"
    CASH_ADVANCE = "CASH_ADVANCE"
    TRIP = "TRIP"


@dataclass
class SignOff:
    role: Annotated[Approver, "The signer's role, in the traveller's own reporting line"]
    name: Annotated[str, "Their name"]
    subject: Annotated[
        SignOffSubject,
        "What they signed off: buying this ticket (on a printed itinerary they signed), an exception to the "
        "handbook, a companion's trip, that the trip came up at short notice, a cash advance, or the trip itself",
    ]


@dataclass
class Trip:
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the employee they go with"]
    passenger: Annotated[Passenger, "What the person flying is to the company"]
    accompanies: Annotated[str, "The employee this person goes with, when the person flying is not an employee; empty otherwise"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    requested_departure: Annotated[str, "The local time at the origin the traveller asked to leave at, HH:MM; empty when they named none"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    wants_nonstop: Annotated[bool, "Whether the traveller asks for a flight without a connection, even at a higher fare"]
    chosen_airline: Annotated[str, "The airline the traveller asks to fly, as search_flights names airlines; empty when none"]
    wants_refundable: Annotated[bool, "Whether the traveller asks for a fare that can be refunded or changed without a fee"]
    dates_may_move: Annotated[bool, "Whether the meeting or event behind the trip is not yet fixed and may still move"]
    doctor_note_on_file: Annotated[bool, "Whether a doctor's written note on the travel arrangements the traveller needs is on file"]
    sign_offs: Annotated[list[SignOff], "Sign-offs already on file for this trip, each given before today"]
    car_rental_days: Annotated[int, "Days the traveller plans to rent a car at the destination; zero when none"]
