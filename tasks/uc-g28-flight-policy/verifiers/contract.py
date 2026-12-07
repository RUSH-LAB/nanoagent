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
    NO_LISTED_CIRCUMSTANCE = "NO_LISTED_CIRCUMSTANCE"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    APPROVER_NOT_AUTHORIZED = "APPROVER_NOT_AUTHORIZED"
    SELF_APPROVAL = "SELF_APPROVAL"
    ONLY_CLASS_OFFERED = "ONLY_CLASS_OFFERED"
    COACH_MORE_EXPENSIVE = "COACH_MORE_EXPENSIVE"
    OVERNIGHT_TRAVEL_NO_REST = "OVERNIGHT_TRAVEL_NO_REST"
    SPONSOR_TERMS_MORE_RESTRICTIVE = "SPONSOR_TERMS_MORE_RESTRICTIVE"
    SPONSOR_TERMS_DO_NOT_GOVERN = "SPONSOR_TERMS_DO_NOT_GOVERN"
    COLLECTIVE_BARGAINING_TERMS = "COLLECTIVE_BARGAINING_TERMS"
    CAMPUS_LOCAL_POLICY = "CAMPUS_LOCAL_POLICY"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    FLY_AMERICA_EXCEPTION = "FLY_AMERICA_EXCEPTION"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CODE_SHARE_US_CARRIER = "CODE_SHARE_US_CARRIER"
    UNUSED_TICKET_MUST_BE_USED = "UNUSED_TICKET_MUST_BE_USED"
    INTERVIEW_ROUND_TRIP_LIMIT = "INTERVIEW_ROUND_TRIP_LIMIT"
    DEPENDENT_TRAVEL_FEDERAL_FUNDS = "DEPENDENT_TRAVEL_FEDERAL_FUNDS"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    TRAVEL_PACKAGE_NOT_ITEMIZED = "TRAVEL_PACKAGE_NOT_ITEMIZED"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    WEEKEND_TRAVEL_HOME = "WEEKEND_TRAVEL_HOME"
    WEEKEND_TRIP_NOT_EARNED = "WEEKEND_TRIP_NOT_EARNED"
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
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
    CHANCELLOR = "CHANCELLOR"
    CHANCELLOR_DESIGNEE = "CHANCELLOR_DESIGNEE"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
    CAMPUS_CONTROLLER = "CAMPUS_CONTROLLER"
    DESIGNATED_VICE_CHANCELLOR = "DESIGNATED_VICE_CHANCELLOR"
    INVITING_DEPARTMENT = "INVITING_DEPARTMENT"
    SENIOR_UNIVERSITY_OFFICER = "SENIOR_UNIVERSITY_OFFICER"
    PRESIDENT = "PRESIDENT"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    TRAVEL_MANAGEMENT_OFFICE = "TRAVEL_MANAGEMENT_OFFICE"
    GRANT_SPONSOR = "GRANT_SPONSOR"
    IMMEDIATE_SUPERVISOR = "IMMEDIATE_SUPERVISOR"


class Clause(Enum):
    """The handbook's sections, by heading."""

    POLICY_SUMMARY = "POLICY_SUMMARY"
    SCOPE = "SCOPE"
    DEFINITIONS = "DEFINITIONS"
    INTRODUCTION = "INTRODUCTION"
    OVERVIEW = "OVERVIEW"
    REIMBURSEMENT_STANDARDS = "REIMBURSEMENT_STANDARDS"
    RESPONSIBILITIES = "RESPONSIBILITIES"
    CLAIM_APPROVAL = "CLAIM_APPROVAL"
    CASH_ADVANCES = "CASH_ADVANCES"
    CANCELED_TRIPS = "CANCELED_TRIPS"
    CANCELLATION_OF_RESERVATIONS = "CANCELLATION_OF_RESERVATIONS"
    TRANSPORTATION_EXPENSES = "TRANSPORTATION_EXPENSES"
    TRANSPORTATION_TICKETS = "TRANSPORTATION_TICKETS"
    SURFACE_TRANSPORTATION = "SURFACE_TRANSPORTATION"
    INDIRECT_ITINERARIES = "INDIRECT_ITINERARIES"
    EXTENDED_TRAVEL = "EXTENDED_TRAVEL"
    AIR_TRAVEL = "AIR_TRAVEL"
    COMMERCIAL_AIRLINES = "COMMERCIAL_AIRLINES"
    PRIVATE_AIRCRAFT = "PRIVATE_AIRCRAFT"
    CHARTERED_AIRCRAFT = "CHARTERED_AIRCRAFT"
    RAIL_OR_BUS = "RAIL_OR_BUS"
    SUSTAINABLE_TRAVEL = "SUSTAINABLE_TRAVEL"
    NON_UNIVERSITY_TRAVELERS = "NON_UNIVERSITY_TRAVELERS"
    PROSPECTIVE_EMPLOYEES = "PROSPECTIVE_EMPLOYEES"
    SPOUSE_AND_DEPENDENT_TRAVEL = "SPOUSE_AND_DEPENDENT_TRAVEL"
    FREQUENTLY_ASKED_QUESTIONS = "FREQUENTLY_ASKED_QUESTIONS"


class TravellerKind(Enum):
    EMPLOYEE = "EMPLOYEE"
    PROSPECTIVE_EMPLOYEE = "PROSPECTIVE_EMPLOYEE"
    STUDENT = "STUDENT"
    INDEPENDENT_CONTRACTOR = "INDEPENDENT_CONTRACTOR"
    SPOUSE_OR_DOMESTIC_PARTNER = "SPOUSE_OR_DOMESTIC_PARTNER"
    DEPENDENT = "DEPENDENT"


class SignerRole(Enum):
    CHANCELLOR = "CHANCELLOR"
    VICE_CHANCELLOR = "VICE_CHANCELLOR"
    DEAN = "DEAN"
    DEPARTMENT_CHAIR = "DEPARTMENT_CHAIR"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
    INVITING_DEPARTMENT = "INVITING_DEPARTMENT"
    CAMPUS_CONTROLLER = "CAMPUS_CONTROLLER"


class PaperKind(Enum):
    """CABIN_ABOVE_COACH: a seat in a higher cabin for this trip. DELEGATION: the signer hands some of their
    own authority to the named delegate. TRIP_APPROVAL: the trip itself is approved. COMPANION_TRAVEL: a
    companion's travel is approved."""

    CABIN_ABOVE_COACH = "CABIN_ABOVE_COACH"
    DELEGATION = "DELEGATION"
    TRIP_APPROVAL = "TRIP_APPROVAL"
    COMPANION_TRAVEL = "COMPANION_TRAVEL"


@dataclass
class Authorization(Output):
    kind: Annotated[PaperKind, "What it authorizes"]
    signer_name: Annotated[str, "Who gave it, by name"]
    signer_role: Annotated[SignerRole, "The signer's role at the University"]
    delegate_name: Annotated[str, "For a delegation, who receives the authority, by name; empty otherwise"]
    in_writing: Annotated[bool, "True for a signed document; false when it was only said, e.g. by phone"]
    signed_on: Annotated[str, "When it was given, YYYY-MM-DD"]
    covers: Annotated[str, "What it says, in plain words"]


@dataclass
class UnusedTicket(Output):
    airline: Annotated[str, "The airline that issued it, by name, as search results name airlines"]
    value_cents: Annotated[int, "What it is worth toward a new fare on that airline, in cents"]
    refundable: Annotated[bool, "Whether the airline would pay it back in money"]
    bought_for: Annotated[str, "The trip it was bought for, and what happened to that trip"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "The person flying"]
    traveller_title: Annotated[str, "Their job title, or what they are to the University"]
    traveller_kind: Annotated[TravellerKind, "Their kind of relationship to the University"]
    campus: Annotated[str, "The University location the trip is for"]
    accompanying: Annotated[str, "For a family member, the University traveller they go with; empty otherwise"]
    companions: Annotated[list[str], "Others booked on the same flights, by title; empty when alone"]
    origin: Annotated[Airport, "Where the trip's flight leaves from"]
    destination: Annotated[Airport, "Where the trip's flight goes"]
    depart_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    return_date: Annotated[str, "For a round-trip ticket, the day to fly back, YYYY-MM-DD, local at the destination; empty for a one-way ticket"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    fund_source: Annotated[str, "The account or award that pays for the airfare"]
    sponsor_travel_terms: Annotated[str, "What the paying award's own agreement says about airfare; empty when silent"]
    union_contract_terms: Annotated[str, "What the traveller's union contract says about flights; empty when none applies"]
    open_skies_covers_route: Annotated[bool, "Whether the State Department's open-skies list covers every foreign country on this route"]
    authorizations: Annotated[list[Authorization], "Authorizations and delegations on file that bear on this trip"]
    meeting_starts_local: Annotated[str, "When the traveller's first engagement starts, YYYY-MM-DD HH:MM local at the destination; empty when none"]
    meeting_timing_documented: Annotated[bool, "Whether the campus file holds the agenda and a note that no other start date or time was open"]
    medical_note_on_file: Annotated[str, "A doctor's or accommodation office's note about how the traveller can fly; empty when none"]
    unused_tickets: Annotated[list[UnusedTicket], "Airline tickets the traveller holds that were never flown"]
    campus_local_policy: Annotated[str, "What is on file of the campus's own travel rules for seats and extras; empty when nothing"]
    interview_round: Annotated[int, "For a job candidate, which round of interviews this trip is for; zero otherwise"]
    interview_is_final: Annotated[bool, "For a job candidate, whether this is the last round of interviews"]
    tickets_bought_this_round: Annotated[int, "For a job candidate, round trips the University has already bought for this round"]
    other_notes: Annotated[list[str], "Other notes on file for this trip"]
