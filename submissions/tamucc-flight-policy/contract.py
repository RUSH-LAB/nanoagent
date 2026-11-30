"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only.

The first part is the original-handbook template's shared contract and is the same in every plugin made from
it. The HANDBOOK-SPECIFIC part in the middle is filled per handbook: the scenario ids, the closed lists of
approvers and sections, and the trip record; the shared inputs and outputs after it refer to those names.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output

# ---------------------------------------------------------------------------------------------------------
# SHARED (template): keep identical across plugins, except the agent task's id in Task.BOOK_FLIGHT.
# ---------------------------------------------------------------------------------------------------------


class Tool(Enum):
    BOOKING_REQUIREMENTS = "booking_requirements"
    GET_TRIP = "get_trip"
    SEARCH_FLIGHTS = "search_flights"
    SOLVE_BOOKING = "solve_booking"


class Task(Enum):
    BOOKING_REQUIREMENTS = "booking-requirements"
    SEARCH_FLIGHTS = "search-flights"
    BOOK_FLIGHT = "book-tamucc-flight"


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
    STATE_CONTRACT_AIRLINE = "STATE_CONTRACT_AIRLINE"
    CONTRACT_EXCEPTION_DOCUMENTED = "CONTRACT_EXCEPTION_DOCUMENTED"
    PREMIUM_CABIN_APPROVED = "PREMIUM_CABIN_APPROVED"
    PRIOR_APPROVAL_ON_FILE = "PRIOR_APPROVAL_ON_FILE"
    REFUNDABLE_FARE_APPROVED = "REFUNDABLE_FARE_APPROVED"
    COMPANION_TRAVEL_AUTHORIZED = "COMPANION_TRAVEL_AUTHORIZED"
    STATE_FUNDS_NOT_ALLOWED = "STATE_FUNDS_NOT_ALLOWED"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    WEEKEND_TRAVEL_HOME = "WEEKEND_TRAVEL_HOME"
    WEEKEND_TRIP_NOT_EARNED = "WEEKEND_TRIP_NOT_EARNED"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    EXTENDED_TRAVEL_SAVINGS = "EXTENDED_TRAVEL_SAVINGS"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"


class TripType(Enum):
    ONE_WAY = "ONE_WAY"
    ROUND_TRIP = "ROUND_TRIP"


class Topic(Enum):
    ALL = "ALL"
    FIELDS = "FIELDS"
    AIRPORTS = "AIRPORTS"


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


# ---------------------------------------------------------------------------------------------------------
# HANDBOOK-SPECIFIC: Texas A&M University-Corpus Christi, Travel Guidebook (revised February 2022).
# ---------------------------------------------------------------------------------------------------------


class Scenario(Enum):
    ASTER_DUNE = "aster-dune"
    BASIL_COVE = "basil-cove"
    CEDAR_WREN = "cedar-wren"
    DAHLIA_RIDGE = "dahlia-ridge"
    ELDER_MOSS = "elder-moss"
    FENNEL_BAY = "fennel-bay"
    GORSE_HOLLOW = "gorse-hollow"
    HERON_FLATS = "heron-flats"
    IRIS_MESA = "iris-mesa"
    JUNIPER_REEF = "juniper-reef"
    KESTREL_POND = "kestrel-pond"
    LAUREL_CREST = "laurel-crest"
    MARSH_LILY = "marsh-lily"
    NUTMEG_BLUFF = "nutmeg-bluff"
    OLIVE_TERN = "olive-tern"
    PECAN_SHOAL = "pecan-shoal"
    QUAIL_MEADOW = "quail-meadow"
    REED_HARBOR = "reed-harbor"
    SAGE_BAYOU = "sage-bayou"
    TANSY_CREEK = "tansy-creek"
    UMBER_FERN = "umber-fern"
    VERBENA_ISLE = "verbena-isle"
    WILLOW_STRAND = "willow-strand"
    YUCCA_GLEN = "yucca-glen"


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    SUPERVISOR = "SUPERVISOR"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
    DEAN = "DEAN"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    PROVOST = "PROVOST"
    PRESIDENT_CEO = "PRESIDENT_CEO"
    HUMAN_RESOURCES = "HUMAN_RESOURCES"
    SPONSORED_RESEARCH_ADMINISTRATOR = "SPONSORED_RESEARCH_ADMINISTRATOR"
    TRAVEL_OFFICE = "TRAVEL_OFFICE"
    SYSTEM_RISK_MANAGEMENT = "SYSTEM_RISK_MANAGEMENT"
    EXPORT_CONTROL = "EXPORT_CONTROL"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    BOARD_OF_REGENTS = "BOARD_OF_REGENTS"
    CHANCELLOR = "CHANCELLOR"


class Clause(Enum):
    """The handbook's sections, by heading."""

    GENERAL_TRAVEL_REQUIREMENTS = "GENERAL_TRAVEL_REQUIREMENTS"
    CONSERVATION_OF_FUNDS = "CONSERVATION_OF_FUNDS"
    COMBINING_PERSONAL = "COMBINING_PERSONAL"
    APPROVAL_REQUIREMENTS = "APPROVAL_REQUIREMENTS"
    AUSTIN_TRAVEL = "AUSTIN_TRAVEL"
    WASHINGTON_TRAVEL = "WASHINGTON_TRAVEL"
    CONCUR = "CONCUR"
    TRAVEL_CARD_PROGRAM = "TRAVEL_CARD_PROGRAM"
    GENERAL_TRAVEL = "GENERAL_TRAVEL"
    STATE_FUNDS = "STATE_FUNDS"
    SPONSORED_RESEARCH = "SPONSORED_RESEARCH"
    LOCAL_AND_GIFT = "LOCAL_AND_GIFT"
    TRAVELER_RESPONSIBILITIES = "TRAVELER_RESPONSIBILITIES"
    BOOKING_TRAVEL = "BOOKING_TRAVEL"
    PROSPECTIVE_EMPLOYEES = "PROSPECTIVE_EMPLOYEES"
    FUNERAL_ATTENDANCE = "FUNERAL_ATTENDANCE"
    SPOUSAL_TRAVEL = "SPOUSAL_TRAVEL"
    TRAVEL_AGENT = "TRAVEL_AGENT"
    TRAVEL_EXPENSES = "TRAVEL_EXPENSES"
    OUT_OF_STATE_MILEAGE = "OUT_OF_STATE_MILEAGE"
    CAR_RENTAL = "CAR_RENTAL"
    AIR_TRANSPORTATION = "AIR_TRANSPORTATION"
    LODGING = "LODGING"
    FOREIGN_TRAVEL = "FOREIGN_TRAVEL"
    FOREIGN_TRAVEL_APPROVAL = "FOREIGN_TRAVEL_APPROVAL"
    TRAVEL_WARNINGS = "TRAVEL_WARNINGS"
    FLY_AMERICA_ACT = "FLY_AMERICA_ACT"
    STUDENT_TRAVEL = "STUDENT_TRAVEL"
    STUDENT_TRAVEL_FUNDING = "STUDENT_TRAVEL_FUNDING"
    RECRUITMENT_OF_STUDENTS = "RECRUITMENT_OF_STUDENTS"
    ENFORCEMENT = "ENFORCEMENT"


class Passenger(Enum):
    EMPLOYEE = "EMPLOYEE"
    STUDENT = "STUDENT"
    SPOUSE = "SPOUSE"
    PROSPECTIVE_EMPLOYEE = "PROSPECTIVE_EMPLOYEE"


class Purpose(Enum):
    CONFERENCE = "CONFERENCE"
    MEETING = "MEETING"
    RESEARCH = "RESEARCH"
    HEARING = "HEARING"
    RECRUITING = "RECRUITING"
    DONOR_EVENT = "DONOR_EVENT"
    FIELD_COURSE = "FIELD_COURSE"
    PERSONAL = "PERSONAL"


class Funding(Enum):
    STATE_FUNDS = "STATE_FUNDS"
    LOCAL_FUNDS = "LOCAL_FUNDS"
    GIFT_FUNDS = "GIFT_FUNDS"
    FEDERAL_SPONSORED_RESEARCH = "FEDERAL_SPONSORED_RESEARCH"


class Channel(Enum):
    CONCUR_OR_CTP = "CONCUR_OR_CTP"
    OTHER_TRAVEL_AGENT = "OTHER_TRAVEL_AGENT"
    AIRLINE_DIRECT = "AIRLINE_DIRECT"


class SignOffSubject(Enum):
    TRAVEL_REQUEST = "TRAVEL_REQUEST"
    PREMIUM_CABIN = "PREMIUM_CABIN"
    REFUNDABLE_FARE = "REFUNDABLE_FARE"
    SPOUSE_TRAVEL = "SPOUSE_TRAVEL"
    SEAT_FEES = "SEAT_FEES"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The signer's role"]
    name: Annotated[str, "Their name and title"]
    subject: Annotated[
        SignOffSubject,
        "What they signed: the trip's travel request in Concur, a business or first class fare, a refundable "
        "fare, a spouse's trip, or fees for an aisle or extra-legroom seat",
    ]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job or role at the university, or their relation to the employee they go with"]
    passenger: Annotated[Passenger, "What the person flying is to the university"]
    accompanies: Annotated[str, "The employee this person goes with, when the person flying is not an employee; empty otherwise"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    must_arrive_by: Annotated[
        str,
        "The latest local date and time at the destination, YYYY-MM-DD HH:MM, at which the traveller can land and "
        "still do the business; empty when there is no such limit",
    ]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    students_recruited_from: Annotated[str, "For a recruiting trip, where the students it recruits live; empty otherwise"]
    funding: Annotated[Funding, "The kind of university account the trip is charged to"]
    state_contract_airline: Annotated[
        str,
        "The airline Concur shows holding the state's negotiated airline contract for this city pair, as "
        "search_flights names airlines; empty when no airline holds one for it",
    ]
    booking_channel: Annotated[Channel, "How the ticket is bought: in Concur or through CTP, through another travel agent, or from the airline itself"]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    wants_refundable: Annotated[bool, "Whether the traveller asks for a fare that can be refunded or changed without a fee"]
    premium_cabin_reason: Annotated[str, "What the traveller says a business or first class seat would gain the university on this trip; empty when they give nothing"]
    medical_note_with_hr: Annotated[bool, "Whether Human Resources holds a medical document saying the traveller needs a business or first class seat"]
    travel_request_submitted: Annotated[str, "The day the trip's Concur travel request was submitted for approval, YYYY-MM-DD; empty when none was"]
    sign_offs: Annotated[list[SignOff], "Sign-offs already on file for this trip, each given before today"]
    informed_of_trip: Annotated[list[str], "Offices or people already told about this trip, with its timing and purpose; empty when none"]


# ---------------------------------------------------------------------------------------------------------
# SHARED (template), continued: the tools' and tasks' inputs and outputs.
# ---------------------------------------------------------------------------------------------------------


@dataclass
class TaskInput(Output):
    scenario: Annotated[Scenario, "The booking request's case id"]
    request: Annotated[str, "The traveller's request, in their own words"]


@dataclass
class TripInput(Output):
    scenario: Annotated[Scenario, "The booking request's case id, as the task input gives it"]


@dataclass
class TripOutput(Output):
    scenario: Annotated[Scenario, "The case id"]
    request: Annotated[str, "The traveller's request, in their own words"]
    trip: Annotated[Trip, "The trip record behind the request"]


@dataclass
class SearchInput(Output):
    scenario: Annotated[Scenario, "The booking request's case id"]
    origin: Annotated[str, "The airport to leave from: An IATA airport code, e.g. JFK"]
    destination: Annotated[str, "The airport to fly to: An IATA airport code, e.g. JFK"]
    date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport, on or after the booking date"]
    return_date: Annotated[str, "For round-trip fares, the day to fly back, YYYY-MM-DD, local at the destination; empty for one way"]


@dataclass
class SearchOutput(Output):
    note: Annotated[str, "Where the offers come from, and a word when this case lists none for the search"]
    currency: Annotated[str, "The currency of every fare, as an ISO code"]
    offers: Annotated[list[Offer], "Every offer leaving on that local date, in departure order"]


@dataclass
class BookingOutput(Output):
    decision: Annotated[
        Decision,
        "BOOK: buy offer_id now. REFUSE: buy nothing, because the organisation buys no ticket at all for this request. "
        "FLAG_FOR_APPROVAL: hold offer_id and buy nothing yet, because someone must approve it first or "
        "the handbook's words leave the answer open",
    ]
    offer_id: Annotated[str, "The offer bought or held, exactly as search_flights listed it; empty when refusing"]
    cabin: Annotated[Cabin, "That offer's cabin; NONE when refusing"]
    reason_code: Annotated[ReasonCode, "Why, from the closed list"]
    approver: Annotated[
        Approver,
        "The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when "
        "this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED "
        "when a sign-off is needed but the handbook names no role",
    ]
    clause: Annotated[Clause, "The handbook section the decision rests on"]


@dataclass
class SolveOutput(Output):
    trip: Annotated[Trip, "The trip record"]
    offers: Annotated[list[Offer], "Every offer on the trip's route and date"]
    decision: Annotated[Decision, "The correct decision"]
    offer_ids: Annotated[list[str], "Every offer id that is a correct choice; empty when refusing"]
    cabins: Annotated[list[Cabin], "Every correct cabin"]
    reason_codes: Annotated[list[ReasonCode], "Every accepted reason"]
    approvers: Annotated[list[Approver], "Every accepted approver"]
    clauses: Annotated[list[Clause], "Every accepted section"]
    unclear_phrase: Annotated[str, "For a hold over unclear words, those words; empty otherwise"]
    explanation: Annotated[str, "How the answer key reached the answer"]


@dataclass
class FieldHelp(Output):
    name: Annotated[str, "The trip record field's name"]
    kind: Annotated[str, "Its type"]
    description: Annotated[str, "What it means"]


@dataclass
class RequirementsInput(Output):
    topic: Annotated[Topic, "ALL for everything, FIELDS for the trip record's fields, AIRPORTS for the airport list"]


@dataclass
class RequirementsOutput(Output):
    fields: Annotated[list[FieldHelp], "The trip record's fields; empty for AIRPORTS"]
    conventions: Annotated[list[str], "How times, dates, fares and seats work in this world; empty for AIRPORTS"]
    airports: Annotated[list[Airport], "The airports the simulated world knows; empty for FIELDS"]


TOOLS = {
    Tool.BOOKING_REQUIREMENTS: (RequirementsInput, RequirementsOutput),
    Tool.GET_TRIP: (TripInput, TripOutput),
    Tool.SEARCH_FLIGHTS: (SearchInput, SearchOutput),
    Tool.SOLVE_BOOKING: (TaskInput, SolveOutput),
}
TASKS = {
    Task.BOOKING_REQUIREMENTS: (RequirementsInput, RequirementsOutput),
    Task.SEARCH_FLIGHTS: (SearchInput, SearchOutput),
    Task.BOOK_FLIGHT: (TaskInput, BookingOutput),
}
