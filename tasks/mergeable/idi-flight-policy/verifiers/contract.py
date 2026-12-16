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
    CABIN_EXEMPTION_AUTHORIZED = "CABIN_EXEMPTION_AUTHORIZED"
    COURSE_TRAVEL_ECONOMY = "COURSE_TRAVEL_ECONOMY"
    VACATION_SEGMENT_ECONOMY = "VACATION_SEGMENT_ECONOMY"
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    DIRECT_ECONOMICAL_ROUTE = "DIRECT_ECONOMICAL_ROUTE"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    EXTENDED_TRAVEL_SAVINGS = "EXTENDED_TRAVEL_SAVINGS"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"
    TICKET_TOTAL_APPROVED = "TICKET_TOTAL_APPROVED"
    CHOSEN_AIRLINE_AT_LOWEST_FARE = "CHOSEN_AIRLINE_AT_LOWEST_FARE"
    TRAVEL_PACKAGE_NOT_ITEMIZED = "TRAVEL_PACKAGE_NOT_ITEMIZED"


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
    ASSISTANT_DIRECTOR_GENERAL = "ASSISTANT_DIRECTOR_GENERAL"
    DEPUTY_DIRECTOR_GENERAL = "DEPUTY_DIRECTOR_GENERAL"
    DIRECTOR_GENERAL = "DIRECTOR_GENERAL"
    BOARD_CHAIR = "BOARD_CHAIR"
    TRAVEL_AGENCY = "TRAVEL_AGENCY"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    HUMAN_RESOURCES = "HUMAN_RESOURCES"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    SUPERVISOR = "SUPERVISOR"


class Clause(Enum):
    """The handbook's sections, by heading."""

    VERSION_DETAILS = "VERSION_DETAILS"
    INTRODUCTION = "INTRODUCTION"
    AREA_OF_APPLICATION = "AREA_OF_APPLICATION"
    ROLES_RESPONSIBILITIES = "ROLES_RESPONSIBILITIES"
    GUIDING_PRINCIPLES = "GUIDING_PRINCIPLES"
    DEFINITIONS = "DEFINITIONS"
    GENERAL_CONDITIONS = "GENERAL_CONDITIONS"
    PRE_AUTHORISATION = "PRE_AUTHORISATION"
    TRANSPORT_AUTHORISATION = "TRANSPORT_AUTHORISATION"
    COMMERCIAL_TRANSPORTATION = "COMMERCIAL_TRANSPORTATION"
    COMMERCIAL_AIR = "COMMERCIAL_AIR"
    PRIVATE_CAR = "PRIVATE_CAR"
    TRAIN_BUS = "TRAIN_BUS"
    ACCOMMODATION_MEALS = "ACCOMMODATION_MEALS"
    PERSONAL_TRAVEL_VACATION = "PERSONAL_TRAVEL_VACATION"
    SPECIAL_SITUATIONS = "SPECIAL_SITUATIONS"
    ILLNESS_ACCIDENT = "ILLNESS_ACCIDENT"
    TRAVEL_CLAIM = "TRAVEL_CLAIM"
    TIME_COMPENSATION = "TIME_COMPENSATION"


class Passenger(Enum):
    STAFF_MEMBER = "STAFF_MEMBER"
    BOARD_MEMBER = "BOARD_MEMBER"
    FAMILY_MEMBER = "FAMILY_MEMBER"
    CONSULTANT = "CONSULTANT"


class Purpose(Enum):
    MEETING = "MEETING"
    WORKSHOP = "WORKSHOP"
    CONFERENCE = "CONFERENCE"
    COURSE = "COURSE"
    BOARD_MEETING = "BOARD_MEETING"
    FAMILY = "FAMILY"
    PERSONAL = "PERSONAL"


class LeaveTiming(Enum):
    NONE = "NONE"
    BEFORE_EVENT = "BEFORE_EVENT"
    AFTER_EVENT = "AFTER_EVENT"


class SignOffSubject(Enum):
    TRAVEL_AUTHORITY = "TRAVEL_AUTHORITY"
    CABIN_EXEMPTION = "CABIN_EXEMPTION"
    TRAVEL_ADVANCE = "TRAVEL_ADVANCE"
    EXCESS_BAGGAGE = "EXCESS_BAGGAGE"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The signer's role"]
    name: Annotated[str, "Their name"]
    subject: Annotated[
        SignOffSubject,
        "What they signed: the travel authority form for this trip, an exemption letting the traveller fly above "
        "economy, a travel advance, or excess baggage",
    ]
    cabin: Annotated[Cabin, "For an exemption, the cabin above economy it allows; NONE for anything else"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the staff member they go to"]
    passenger: Annotated[Passenger, "What the person flying is to the IDI"]
    goes_to: Annotated[str, "The staff member this person flies to or with, when the person flying is a family member; empty otherwise"]
    based_in: Annotated[str, "Where the traveller lives and works"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    engagement_starts: Annotated[
        str, "When the work at the destination begins: YYYY-MM-DD HH:MM, local time there; empty when there is none"
    ]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    requested_connection: Annotated[str, "The airport the traveller asks to change planes at, as an IATA code; empty when none"]
    leave_attached: Annotated[
        LeaveTiming, "Whether the traveller takes vacation leave just before or just after the event, so this flight starts or ends it"
    ]
    usual_travel_date: Annotated[
        str, "The day the traveller would have left with no leave attached, YYYY-MM-DD; empty when no leave is attached"
    ]
    medical_certificate_on_file: Annotated[bool, "Whether a doctor's certificate of a medical need to fly above economy is on file"]
    staff_ill_on_duty: Annotated[
        bool, "When a family member flies: whether the staff member they go to fell ill or was injured while travelling for the IDI and needs them there"
    ]
    exemption_pending: Annotated[
        bool, "Whether the traveller has applied to fly above economy and the application is still undecided"
    ]
    sign_offs: Annotated[list[SignOff], "Sign-offs already on file for this trip, each given before today"]
