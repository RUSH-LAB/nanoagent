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
    BOOK_FLIGHT = "book-dollar-general-flight"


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
    INTERCONTINENTAL_BUSINESS_CLASS = "INTERCONTINENTAL_BUSINESS_CLASS"
    CLASS_EXCEPTION_APPROVED = "CLASS_EXCEPTION_APPROVED"
    SHORT_NOTICE_APPROVED = "SHORT_NOTICE_APPROVED"
    REQUESTED_TIME_WINDOW = "REQUESTED_TIME_WINDOW"
    COMBINED_TRIP_NO_EXTRA_COST = "COMBINED_TRIP_NO_EXTRA_COST"
    COMBINED_TRIP_EXTRA_COST = "COMBINED_TRIP_EXTRA_COST"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    NEXT_OF_KIN_TRAVEL = "NEXT_OF_KIN_TRAVEL"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"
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
# HANDBOOK-SPECIFIC: Dollar General Travel & Expense and Corporate Card Use Policy (2013).
# ---------------------------------------------------------------------------------------------------------


class Scenario(Enum):
    AMBER_KILN = "amber-kiln"
    BIRCH_LAGOON = "birch-lagoon"
    CINDER_MOTH = "cinder-moth"
    DOVE_QUARRY = "dove-quarry"
    ELM_SPARROW = "elm-sparrow"
    FABLE_ORCHID = "fable-orchid"
    GARNET_SLUICE = "garnet-sluice"
    HAZEL_TARN = "hazel-tarn"
    IVORY_WICK = "ivory-wick"
    JUNIPER_CRAG = "juniper-crag"
    KESTREL_MIRE = "kestrel-mire"
    LARK_BRAMBLE = "lark-bramble"
    MALLOW_SPIRE = "mallow-spire"
    NETTLE_FJORD = "nettle-fjord"
    ORIOLE_DUNE = "oriole-dune"
    PLUM_CAIRN = "plum-cairn"
    QUINCE_HEATH = "quince-heath"
    ROOK_MEADOW = "rook-meadow"
    SORREL_LEDGE = "sorrel-ledge"
    THISTLE_BAY = "thistle-bay"
    UMBER_VALE = "umber-vale"
    VETCH_HARBOR = "vetch-harbor"
    WREN_COBBLE = "wren-cobble"
    YARROW_PIKE = "yarrow-pike"


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    SENIOR_MANAGER = "SENIOR_MANAGER"
    DISTRICT_MANAGER = "DISTRICT_MANAGER"
    COMPANY_OFFICER = "COMPANY_OFFICER"
    TRAVEL_ADMINISTRATOR = "TRAVEL_ADMINISTRATOR"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
    DEPARTMENT_VICE_PRESIDENT = "DEPARTMENT_VICE_PRESIDENT"
    DIRECTOR_ADMINISTRATIVE_SERVICES = "DIRECTOR_ADMINISTRATIVE_SERVICES"
    CARD_ADMINISTRATOR = "CARD_ADMINISTRATOR"
    STORE_MANAGER = "STORE_MANAGER"
    CONTROLLER = "CONTROLLER"
    HUMAN_RESOURCES = "HUMAN_RESOURCES"
    PROJECT_MANAGER = "PROJECT_MANAGER"


class Clause(Enum):
    """The handbook's sections, by heading."""

    PURPOSE_AND_SCOPE = "PURPOSE_AND_SCOPE"
    RESPONSIBILITY = "RESPONSIBILITY"
    CORPORATE_CARD = "CORPORATE_CARD"
    APPROVED_USES = "APPROVED_USES"
    CARD_EXPENSES = "CARD_EXPENSES"
    ARRANGING_TRAVEL = "ARRANGING_TRAVEL"
    TRAVEL_AUTHORIZATION = "TRAVEL_AUTHORIZATION"
    PURPOSE_OF_TRIP = "PURPOSE_OF_TRIP"
    ADVANCED_BOOKING = "ADVANCED_BOOKING"
    BOOKING_ONLINE = "BOOKING_ONLINE"
    PREFERRED_AIRLINES = "PREFERRED_AIRLINES"
    SPOUSE_AND_PERSONAL = "SPOUSE_AND_PERSONAL"
    INTERNATIONAL_TRAVEL = "INTERNATIONAL_TRAVEL"
    AIR_TRAVEL = "AIR_TRAVEL"
    AIRLINE_RESERVATIONS = "AIRLINE_RESERVATIONS"
    CLASS_OF_SERVICE = "CLASS_OF_SERVICE"
    LOWEST_AIRFARE = "LOWEST_AIRFARE"
    CHANGING_RESERVATIONS = "CHANGING_RESERVATIONS"
    FREQUENT_FLYER = "FREQUENT_FLYER"
    UNUSED_TICKETS = "UNUSED_TICKETS"
    SATURDAY_STAY = "SATURDAY_STAY"
    TRAVELING_TOGETHER = "TRAVELING_TOGETHER"
    DELAYS = "DELAYS"
    LUGGAGE = "LUGGAGE"
    RENTAL_CARS = "RENTAL_CARS"
    HOTELS = "HOTELS"
    EMPLOYEE_MEALS = "EMPLOYEE_MEALS"
    FAMILY_EXPENSES = "FAMILY_EXPENSES"
    BAGGAGE_CHARGES = "BAGGAGE_CHARGES"
    NON_REIMBURSABLE = "NON_REIMBURSABLE"
    REIMBURSEMENT_EXCEPTIONS = "REIMBURSEMENT_EXCEPTIONS"


class Passenger(Enum):
    EMPLOYEE = "EMPLOYEE"
    SPOUSE_OR_COMPANION = "SPOUSE_OR_COMPANION"
    JOB_CANDIDATE = "JOB_CANDIDATE"
    VENDOR = "VENDOR"


class Workplace(Enum):
    STORE_SUPPORT_CENTER = "STORE_SUPPORT_CENTER"
    STORE = "STORE"
    DISTRIBUTION_CENTER = "DISTRIBUTION_CENTER"


class Purpose(Enum):
    STORE_VISIT = "STORE_VISIT"
    VENDOR_MEETING = "VENDOR_MEETING"
    INTERNAL_MEETING = "INTERNAL_MEETING"
    TRAINING = "TRAINING"
    CONFERENCE = "CONFERENCE"
    SITE_SELECTION = "SITE_SELECTION"
    PERSONAL = "PERSONAL"


class Routing(Enum):
    ANY = "ANY"
    NONSTOP = "NONSTOP"


class SignOffSubject(Enum):
    TRIP = "TRIP"
    BUSINESS_CLASS = "BUSINESS_CLASS"
    HARDSHIP = "HARDSHIP"
    SHORT_NOTICE = "SHORT_NOTICE"
    COMBINED_PERSONAL_TRAVEL = "COMBINED_PERSONAL_TRAVEL"
    GROUP_TRAVEL = "GROUP_TRAVEL"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The signer's role"]
    name: Annotated[str, "Their name"]
    title: Annotated[str, "Their job title"]
    subject: Annotated[SignOffSubject, "What they signed off: the trip itself, a business cabin, a hardship, a booking made close to the day, personal days added to the trip, or colleagues flying together"]
    written_to_travel_administrator: Annotated[bool, "Whether a copy of this sign-off went, as a letter or an e-mail, to the company's Travel Administrator"]


@dataclass
class ColleagueFlight(Output):
    name: Annotated[str, "The colleague's name"]
    title: Annotated[str, "Their job title"]
    department: Annotated[str, "Their department"]
    is_officer: Annotated[bool, "Whether this colleague is an officer of the company"]
    flight_number: Annotated[str, "The flight they are ticketed on, e.g. DL 412"]
    date: Annotated[str, "That flight's local departure date, YYYY-MM-DD"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the employee they go with"]
    passenger: Annotated[Passenger, "What the person flying is to the company"]
    accompanies: Annotated[str, "The employee this person goes with, when the person flying is not an employee; empty otherwise"]
    workplace: Annotated[Workplace, "Where the employee (or the employee accompanied) works"]
    department: Annotated[str, "Which department the employee works in"]
    is_officer: Annotated[bool, "Whether the traveller is an officer of the company"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave for the business, YYYY-MM-DD: the local date at the origin airport"]
    personal_travel_date: Annotated[str, "Another day to leave that the traveller asks for to fit personal plans, YYYY-MM-DD local at the origin; empty when none"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    late_booking_reason: Annotated[str, "The business reason the traveller gives for booking close to the day; empty when none is given"]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    requested_routing: Annotated[Routing, "NONSTOP when the traveller asks for a nonstop flight; ANY otherwise"]
    requested_time: Annotated[str, "The time the traveller asks to leave or to land, HH:MM, local at that airport on the day to leave; empty when they name no time"]
    requested_time_is_arrival: Annotated[bool, "True when requested_time is when they want to land at the destination; false when it is when they want to leave the origin"]
    preferred_airline: Annotated[str, "The airline the traveller asks to fly, as search_flights names airlines; empty when none"]
    hardship_on_file: Annotated[bool, "Whether a hardship of the traveller (a medical or other condition that makes the standard cabin hard for them) is on file"]
    sign_offs: Annotated[list[SignOff], "Sign-offs already on file for this trip, each given before today"]
    colleagues_on_flights: Annotated[list[ColleagueFlight], "Colleagues already ticketed on flights of this route and date"]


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
