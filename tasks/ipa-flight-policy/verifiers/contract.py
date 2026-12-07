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
    REST_STOP_PERMITTED = "REST_STOP_PERMITTED"
    REST_STOP_CONDITIONS_NOT_MET = "REST_STOP_CONDITIONS_NOT_MET"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    FLY_AMERICA_EXCEPTION = "FLY_AMERICA_EXCEPTION"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    TRAVELER_PAYS_DIFFERENCE = "TRAVELER_PAYS_DIFFERENCE"
    POLICY_EXCEPTION_APPROVED = "POLICY_EXCEPTION_APPROVED"
    COMPANION_TRAVEL_AUTHORIZED = "COMPANION_TRAVEL_AUTHORIZED"
    BUSINESS_NEED_TIMING = "BUSINESS_NEED_TIMING"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    WEEKEND_TRAVEL_HOME = "WEEKEND_TRAVEL_HOME"
    WEEKEND_TRIP_NOT_EARNED = "WEEKEND_TRIP_NOT_EARNED"
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"
    TRAVEL_PACKAGE_NOT_ITEMIZED = "TRAVEL_PACKAGE_NOT_ITEMIZED"
    TICKET_TOTAL_APPROVED = "TICKET_TOTAL_APPROVED"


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
    ASSIGNMENT_SUPERVISOR = "ASSIGNMENT_SUPERVISOR"
    COUNTRY_DIRECTOR = "COUNTRY_DIRECTOR"
    GLOBAL_TEAM_DIRECTOR = "GLOBAL_TEAM_DIRECTOR"
    BUDGET_HOLDER = "BUDGET_HOLDER"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    AGREEMENT_OFFICER = "AGREEMENT_OFFICER"
    GRANTS_TEAM = "GRANTS_TEAM"
    GLOBAL_OPERATIONS = "GLOBAL_OPERATIONS"
    TRAVEL_AGENCY = "TRAVEL_AGENCY"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    CHIEF_EXECUTIVE = "CHIEF_EXECUTIVE"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"


class Clause(Enum):
    """The handbook's sections, by heading."""

    PURPOSE_AND_SCOPE = "PURPOSE_AND_SCOPE"
    APPLICABILITY = "APPLICABILITY"
    ROLES_AND_RESPONSIBILITIES = "ROLES_AND_RESPONSIBILITIES"
    POLICIES = "POLICIES"
    POLICY_IMPLEMENTATION = "POLICY_IMPLEMENTATION"
    TRAVEL_APPROVAL = "TRAVEL_APPROVAL"
    TRAVEL_ADVANCES = "TRAVEL_ADVANCES"
    TRAVEL_EXPENSES = "TRAVEL_EXPENSES"
    PER_DIEM = "PER_DIEM"
    SAFETY_AND_SECURITY = "SAFETY_AND_SECURITY"
    TRAVEL_DOCUMENTATION = "TRAVEL_DOCUMENTATION"
    AIRFARE = "AIRFARE"
    GROUND_TRANSPORTATION = "GROUND_TRANSPORTATION"
    LODGING = "LODGING"
    COMMUNICATION = "COMMUNICATION"
    PROPERTY_AND_EQUIPMENT = "PROPERTY_AND_EQUIPMENT"
    USG_FUNDED_TRAVEL = "USG_FUNDED_TRAVEL"
    GUIDANCE = "GUIDANCE"
    PREPARING_FOR_TRAVEL = "PREPARING_FOR_TRAVEL"
    DURING_AND_AFTER_TRAVEL = "DURING_AND_AFTER_TRAVEL"
    REIMBURSABLE_EXPENSES = "REIMBURSABLE_EXPENSES"
    US_GOVERNMENT_PROCEDURE = "US_GOVERNMENT_PROCEDURE"


class Passenger(Enum):
    EMPLOYEE = "EMPLOYEE"
    CONSULTANT = "CONSULTANT"
    SPOUSE = "SPOUSE"
    CHILD = "CHILD"


class StaffUnit(Enum):
    GLOBAL_TEAM = "GLOBAL_TEAM"
    COUNTRY_OFFICE = "COUNTRY_OFFICE"


class Purpose(Enum):
    PROJECT_WORK = "PROJECT_WORK"
    TRAINING = "TRAINING"
    CONFERENCE = "CONFERENCE"
    DONOR_MEETING = "DONOR_MEETING"
    PARTNER_MEETING = "PARTNER_MEETING"
    PERSONAL = "PERSONAL"


class Funding(Enum):
    OVERHEAD = "OVERHEAD"
    US_GOVERNMENT = "US_GOVERNMENT"


class SignOffSubject(Enum):
    TRIP = "TRIP"
    UPGRADE_EXCEPTION = "UPGRADE_EXCEPTION"
    COMPANION_TRAVEL = "COMPANION_TRAVEL"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The signer's role toward this traveller"]
    name: Annotated[str, "Their name"]
    subject: Annotated[
        SignOffSubject,
        "What they signed off: the trip itself (its dates, air itinerary and fare as the request describes them, "
        "with any personal change the request names), a cabin above economy as an exception, or a family "
        "member's travel",
    ]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the employee they go with"]
    passenger: Annotated[Passenger, "What the person flying is to the organisation"]
    accompanies: Annotated[str, "The employee this person goes with, when the person flying is family; empty otherwise"]
    staff_unit: Annotated[StaffUnit, "Where the employee works (for family, the employee they go with): the global team or a country office"]
    home_airport: Annotated[Airport, "The airport of the traveller's home base"]
    origin: Annotated[Airport, "Where this flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    business_starts: Annotated[str, "When the work at the destination begins, YYYY-MM-DD HH:MM, local time there; empty when the trip has no work"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    funding: Annotated[Funding, "What pays for the trip: overhead funds, or an award from a US federal agency"]
    funding_source: Annotated[str, "The fund or award charged, in plain words"]
    award_terms: Annotated[str, "What the award's own terms ask before travel, in plain words; empty when no award pays"]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    chosen_airline: Annotated[str, "The airline the traveller asks to fly, as search_flights names airlines; empty when none"]
    pays_difference: Annotated[bool, "Whether the traveller offers to pay, from their own money, whatever their wish costs above the fare otherwise bought"]
    wants_refundable: Annotated[bool, "Whether the traveller asks for a fare that can be refunded"]
    wants_overnight_stop: Annotated[bool, "Whether the traveller asks to break the journey with a hotel night on the way"]
    medical_note_date: Annotated[str, "The date written on a doctor's signed letter on file about the seat the traveller needs, YYYY-MM-DD; empty when none"]
    global_operations_told: Annotated[str, "The day the Global Operations team was told of this trip, YYYY-MM-DD; empty when it was not"]
    sign_offs: Annotated[list[SignOff], "Sign-offs already on file for this trip, each given before today"]
