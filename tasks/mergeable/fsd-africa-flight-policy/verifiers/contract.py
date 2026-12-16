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
    DIRECT_FLIGHT_PREFERRED = "DIRECT_FLIGHT_PREFERRED"
    FLEXIBLE_FARE_APPROVED = "FLEXIBLE_FARE_APPROVED"
    ECONOMY_CLASS_LIMIT = "ECONOMY_CLASS_LIMIT"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    WEEKEND_TRAVEL_HOME = "WEEKEND_TRAVEL_HOME"
    WEEKEND_TRIP_NOT_EARNED = "WEEKEND_TRIP_NOT_EARNED"
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    EXTENDED_TRAVEL_SAVINGS = "EXTENDED_TRAVEL_SAVINGS"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"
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


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    PILLAR_HEAD = "PILLAR_HEAD"
    LINE_MANAGER = "LINE_MANAGER"
    DIRECTOR_CORPORATE_SERVICES = "DIRECTOR_CORPORATE_SERVICES"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    CHIEF_EXECUTIVE = "CHIEF_EXECUTIVE"
    BOARD_CHAIR = "BOARD_CHAIR"
    DIRECTOR_HR = "DIRECTOR_HR"
    OFFICE_ADMINISTRATOR = "OFFICE_ADMINISTRATOR"
    SUPERVISOR = "SUPERVISOR"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    TRAVEL_MANAGER = "TRAVEL_MANAGER"


class Clause(Enum):
    """The handbook's sections, by heading."""

    POLICY_SUMMARY = "POLICY_SUMMARY"
    DOCUMENT_CONTROL = "DOCUMENT_CONTROL"
    POLICY_STATEMENT = "POLICY_STATEMENT"
    OPERATING_PRINCIPLES = "OPERATING_PRINCIPLES"
    TRANSPORTATION = "TRANSPORTATION"
    AIR_TRAVEL = "AIR_TRAVEL"
    RAIL_TRAVEL = "RAIL_TRAVEL"
    TAXI_CAR_TRAVEL = "TAXI_CAR_TRAVEL"
    ACCOMMODATION = "ACCOMMODATION"
    ACCOMMODATION_GENERAL = "ACCOMMODATION_GENERAL"
    MAJOR_CITIES = "MAJOR_CITIES"
    EXPENSES = "EXPENSES"
    HOTEL_COSTS = "HOTEL_COSTS"
    SUBSISTENCE = "SUBSISTENCE"
    PHONE_CALLS = "PHONE_CALLS"
    FOREIGN_CURRENCY = "FOREIGN_CURRENCY"
    PASSPORT_RENEWAL = "PASSPORT_RENEWAL"
    NON_REIMBURSABLE = "NON_REIMBURSABLE"
    BUSINESS_HOSPITALITY = "BUSINESS_HOSPITALITY"
    STAFF_ENTERTAINMENT = "STAFF_ENTERTAINMENT"
    SAFETY_AND_SECURITY = "SAFETY_AND_SECURITY"
    EMERGENCIES = "EMERGENCIES"
    GROUP_TRAVEL = "GROUP_TRAVEL"
    VISAS_AND_MEDICAL = "VISAS_AND_MEDICAL"
    HEALTH_AND_SAFETY = "HEALTH_AND_SAFETY"
    CARBON_FOOTPRINT = "CARBON_FOOTPRINT"


class Role(Enum):
    STAFF = "STAFF"
    EXECUTIVE_DIRECTOR = "EXECUTIVE_DIRECTOR"
    NON_EXECUTIVE_DIRECTOR = "NON_EXECUTIVE_DIRECTOR"
    CONSULTANT = "CONSULTANT"
    RELATIVE_OF_STAFF = "RELATIVE_OF_STAFF"


class Purpose(Enum):
    PROGRAMME_WORK = "PROGRAMME_WORK"
    PARTNER_MEETING = "PARTNER_MEETING"
    CONFERENCE = "CONFERENCE"
    BOARD_MEETING = "BOARD_MEETING"
    TRAINING_COURSE = "TRAINING_COURSE"
    STAFF_EVENT = "STAFF_EVENT"
    PERSONAL = "PERSONAL"


class SignOffSubject(Enum):
    TRIP = "TRIP"
    FLEXIBLE_FARE = "FLEXIBLE_FARE"
    CABIN = "CABIN"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The signer's role"]
    name: Annotated[str, "Their name"]
    subject: Annotated[
        SignOffSubject,
        "What they signed off: the trip itself, buying a fare that can be refunded or changed without a fee, "
        "or a class of travel above the one the policy permits for the trip (an exception)",
    ]


@dataclass
class ColleagueBooking(Output):
    carrier: Annotated[str, "The airline, as search_flights names airlines"]
    depart_local: Annotated[str, "When that flight leaves: YYYY-MM-DD HH:MM, local time at the origin airport"]
    members: Annotated[int, "How many members of the executive committee (ExCo) or the Board are already booked on it"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the staff member they go with"]
    role: Annotated[Role, "What the person flying is to FSD Africa"]
    accompanies: Annotated[str, "The staff member this person goes with, when the person flying is a relative; empty otherwise"]
    job_grade: Annotated[int, "The staff member's job grade (JG) on FSD Africa's scale; zero for anyone who holds none"]
    works_remotely: Annotated[bool, "Whether the traveller is a remote worker, based away from any FSD Africa office"]
    exco_or_board_member: Annotated[bool, "Whether the traveller is a member of the ExCo (executive committee) or of the Board"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    work_starts: Annotated[str, "When the traveller is due at the work, event or meeting: YYYY-MM-DD HH:MM, local time at the destination; empty when there is none"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    wants_flexible_fare: Annotated[bool, "Whether the traveller asks for a fare that can be refunded or changed without a fee"]
    dates_may_move: Annotated[bool, "Whether the meeting or event behind the trip is not yet fixed and may still move"]
    earlier_business_flights: Annotated[
        list[str],
        "For a Board director: the dates (YYYY-MM-DD) of the business-class flights FSD Africa has paid for them "
        "so far this calendar year, before this one, each a one-way ticket; empty for anyone else",
    ]
    colleagues_booked: Annotated[list[ColleagueBooking], "Flights on this route and day on which ExCo or Board members are already booked"]
    sign_offs: Annotated[list[SignOff], "Sign-offs already on file for this trip, each given before today"]
