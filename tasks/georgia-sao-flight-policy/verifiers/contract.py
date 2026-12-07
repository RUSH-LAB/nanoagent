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
    HIGHER_CLASS_APPROVED = "HIGHER_CLASS_APPROVED"
    ABOVE_BUSINESS_PROHIBITED = "ABOVE_BUSINESS_PROHIBITED"
    CONNECTION_SAVINGS_REQUIRED = "CONNECTION_SAVINGS_REQUIRED"
    CONNECTION_NOT_REQUIRED = "CONNECTION_NOT_REQUIRED"
    LOWER_FARE_NEAR_PREFERRED_TIME = "LOWER_FARE_NEAR_PREFERRED_TIME"
    REFUNDABLE_DIFFERENCE_WITHIN_LIMIT = "REFUNDABLE_DIFFERENCE_WITHIN_LIMIT"
    AIRLINE_CREDIT_MUST_BE_USED = "AIRLINE_CREDIT_MUST_BE_USED"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    COMBINED_TRIP_NO_ADDED_COST = "COMBINED_TRIP_NO_ADDED_COST"
    COMBINED_TRIP_ADDED_COST = "COMBINED_TRIP_ADDED_COST"
    CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL = "CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL"
    COMMUTING_NOT_REIMBURSABLE = "COMMUTING_NOT_REIMBURSABLE"
    LATE_BOOKING_EXPLAINED = "LATE_BOOKING_EXPLAINED"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"
    EXTENDED_TRAVEL_SAVINGS = "EXTENDED_TRAVEL_SAVINGS"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"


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
    IMMEDIATE_SUPERVISOR = "IMMEDIATE_SUPERVISOR"
    AGENCY_HEAD = "AGENCY_HEAD"
    HIGHER_LEVEL_AUTHORITY = "HIGHER_LEVEL_AUTHORITY"
    PLANNING_BUDGET_OFFICE = "PLANNING_BUDGET_OFFICE"
    STATE_ACCOUNTING_OFFICE = "STATE_ACCOUNTING_OFFICE"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    TRAVEL_MANAGEMENT_COMPANY = "TRAVEL_MANAGEMENT_COMPANY"
    RISK_MANAGEMENT = "RISK_MANAGEMENT"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    DEPARTMENT_CHAIR = "DEPARTMENT_CHAIR"


class Clause(Enum):
    """The handbook's sections, by heading."""

    INTRODUCTION = "INTRODUCTION"
    COMPLIANCE = "COMPLIANCE"
    GENERAL_PROVISIONS = "GENERAL_PROVISIONS"
    ALL_TRAVEL_EXPENSES = "ALL_TRAVEL_EXPENSES"
    APPROVAL_AUTHORIZATION = "APPROVAL_AUTHORIZATION"
    AGENCY_HEAD_APPROVAL = "AGENCY_HEAD_APPROVAL"
    AIR_TRAVEL = "AIR_TRAVEL"
    AIR_BOOKING = "AIR_BOOKING"
    LOWEST_LOGICAL_AIRFARE = "LOWEST_LOGICAL_AIRFARE"
    CLASS_OF_TICKET = "CLASS_OF_TICKET"
    INTERNATIONAL_TRAVEL = "INTERNATIONAL_TRAVEL"
    ADVANCE_BOOKING = "ADVANCE_BOOKING"
    CONNECTING_FLIGHTS = "CONNECTING_FLIGHTS"
    CANCELLATIONS = "CANCELLATIONS"
    EXCHANGES = "EXCHANGES"
    BAGGAGE_CHARGES = "BAGGAGE_CHARGES"
    OTHER_AIR_EXPENSES = "OTHER_AIR_EXPENSES"
    PRIVATE_AIRCRAFT = "PRIVATE_AIRCRAFT"
    MISCELLANEOUS_EXPENSES = "MISCELLANEOUS_EXPENSES"
    PERSONAL_EXPENSES = "PERSONAL_EXPENSES"
    COMBINING_PERSONAL_TRAVEL = "COMBINING_PERSONAL_TRAVEL"
    MEDICAL_CONDITIONS = "MEDICAL_CONDITIONS"
    POLICY_EXCEPTIONS = "POLICY_EXCEPTIONS"
    INTERNATIONAL_APPENDIX = "INTERNATIONAL_APPENDIX"
    DEFINITIONS = "DEFINITIONS"
    AIRLINES_APPENDIX = "AIRLINES_APPENDIX"


class Passenger(Enum):
    STATE_EMPLOYEE = "STATE_EMPLOYEE"
    FAMILY_MEMBER = "FAMILY_MEMBER"


class Purpose(Enum):
    MEETING = "MEETING"
    CONFERENCE = "CONFERENCE"
    TRAINING = "TRAINING"
    SITE_VISIT = "SITE_VISIT"
    HEARING = "HEARING"
    OFFICE_WORK = "OFFICE_WORK"
    PERSONAL = "PERSONAL"


class Funding(Enum):
    STATE_FUNDS = "STATE_FUNDS"
    FEDERAL_GRANT = "FEDERAL_GRANT"
    PRIVATE_FOUNDATION_GRANT = "PRIVATE_FOUNDATION_GRANT"


class RefundableReason(Enum):
    """Why a refundable fare is asked for."""

    NONE = "NONE"
    DATE_NOT_FINAL = "DATE_NOT_FINAL"
    UPGRADE_ELIGIBILITY = "UPGRADE_ELIGIBILITY"


class Relation(Enum):
    """Who the person who signed is, in relation to the traveller."""

    IMMEDIATE_SUPERVISOR = "IMMEDIATE_SUPERVISOR"
    AGENCY_HEAD = "AGENCY_HEAD"
    AGENCY_HEAD_DESIGNEE = "AGENCY_HEAD_DESIGNEE"
    GOVERNING_BOARD_CHAIR = "GOVERNING_BOARD_CHAIR"
    TRAVELLER_THEMSELF = "TRAVELLER_THEMSELF"


class ApprovalSubject(Enum):
    TRIP = "TRIP"
    INTERNATIONAL_TRIP = "INTERNATIONAL_TRIP"
    PREMIUM_CABIN = "PREMIUM_CABIN"
    ADDED_PERSONAL_DAYS = "ADDED_PERSONAL_DAYS"


@dataclass
class Approval(Output):
    approver_name: Annotated[str, "Who gave it"]
    approver_title: Annotated[str, "Their job title"]
    relation: Annotated[Relation, "Who they are to the traveller"]
    subject: Annotated[ApprovalSubject, "What it covers"]
    wording: Annotated[str, "What it says, word for word"]
    in_writing: Annotated[bool, "True when it is on file as a signed form or email; false when it was only said"]
    given_on: Annotated[str, "The day it was given, YYYY-MM-DD"]


@dataclass
class AirlineCredit(Output):
    airline: Annotated[str, "The airline that holds it"]
    amount_cents: Annotated[int, "Its value, in cents of the search's currency"]
    usable_through: Annotated[str, "The last local departure date of a flight it can pay for, YYYY-MM-DD"]
    source: Annotated[str, "The cancelled ticket it comes from"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the employee they go with"]
    passenger: Annotated[Passenger, "What the person flying is to the state"]
    is_agency_head: Annotated[bool, "True when the traveller is the head of their agency"]
    accompanies: Annotated[str, "For a family member, the employee they go with, by name and title; empty otherwise"]
    agency: Annotated[str, "The state agency or university that employs the traveller, or the employee they go with"]
    residence: Annotated[str, "Where the traveller lives: city and state"]
    primary_workstation: Annotated[str, "The work location the agency has declared for the traveller: place, city and state"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where the traveller has to be"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    return_date: Annotated[str, "For a round-trip ticket, the day the traveller asks to fly back, YYYY-MM-DD; empty for one way"]
    business_return_date: Annotated[
        str, "For a round trip with personal days added, the day the traveller would fly back if the trip held only its working days; empty otherwise"
    ]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    late_booking_explanation: Annotated[
        str, "The traveller's written reason, on file, for booking only a short time before the trip; empty when none"
    ]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    must_arrive_by: Annotated[
        str, "The latest local date and time at the destination, YYYY-MM-DD HH:MM, at which the traveller can land and still do the business; empty when there is no such limit"
    ]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    funding: Annotated[Funding, "Who pays for the trip"]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    prefers_nonstop: Annotated[bool, "True when the traveller asks for a nonstop flight"]
    preferred_departure: Annotated[str, "A local departure time the traveller asks for, HH:MM; empty when none"]
    preference_reason: Annotated[str, "The traveller's reason for that time, in their words; empty when none"]
    refundable_reason: Annotated[RefundableReason, "Why a refundable fare is asked for; NONE when it is not"]
    loyalty_airline: Annotated[str, "An airline the traveller asks for to earn its loyalty points; empty when none"]
    airline_credits: Annotated[list[AirlineCredit], "Credits the traveller holds from cancelled tickets"]
    usable_flights: Annotated[
        list[str], "For a documented medical or mobility need, the only flights that can carry the traveller, as airline name and local departure time HH:MM; empty when no such need"
    ]
    approvals: Annotated[list[Approval], "Sign-offs on file for this trip"]
    notes: Annotated[list[str], "Other facts on file for this trip"]
