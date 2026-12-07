"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only.

The first part is the original-handbook template's shared contract and is the same in every plugin made from
it. The HANDBOOK-SPECIFIC part in the middle is filled per handbook: the scenario ids, the closed lists of
approvers and sections, and the trip record; the shared inputs and outputs after it refer to those names.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

class Output:
    """slimconfig's base of a typed output, which the solver does not need."""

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
    BOOK_FLIGHT = "book-alaska-flight"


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
    LOWEST_CLASS_REQUIRED = "LOWEST_CLASS_REQUIRED"
    LOWEST_CLASS_NOT_AVAILABLE = "LOWEST_CLASS_NOT_AVAILABLE"
    OTHER_CLASS_AUTHORIZED = "OTHER_CLASS_AUTHORIZED"
    COMPLIMENTARY_UPGRADE_ONLY = "COMPLIMENTARY_UPGRADE_ONLY"
    DAY_BEFORE_TRAVEL_ALLOWED = "DAY_BEFORE_TRAVEL_ALLOWED"
    DAY_BEFORE_TRAVEL_NOT_ALLOWED = "DAY_BEFORE_TRAVEL_NOT_ALLOWED"
    EXTRA_NIGHT_ALLOWED = "EXTRA_NIGHT_ALLOWED"
    EXTRA_NIGHT_NOT_ALLOWED = "EXTRA_NIGHT_NOT_ALLOWED"
    TRAVEL_TIME_EXCEPTION_APPROVED = "TRAVEL_TIME_EXCEPTION_APPROVED"
    PRIOR_APPROVAL_ON_FILE = "PRIOR_APPROVAL_ON_FILE"
    TRIP_COST_WITHIN_APPROVAL = "TRIP_COST_WITHIN_APPROVAL"
    TRIP_COST_OVER_APPROVAL = "TRIP_COST_OVER_APPROVAL"
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CONTRACT_FARE_NOT_AVAILABLE = "CONTRACT_FARE_NOT_AVAILABLE"
    E_CERTIFICATE_FOR_STATE_TRAVEL = "E_CERTIFICATE_FOR_STATE_TRAVEL"
    REFUNDABLE_TICKET_AGENCY_DECISION = "REFUNDABLE_TICKET_AGENCY_DECISION"
    TRIP_HOME_AUTHORIZED = "TRIP_HOME_AUTHORIZED"
    TRIP_HOME_NOT_ELIGIBLE = "TRIP_HOME_NOT_ELIGIBLE"
    TRAVELER_BUYS_PERSONAL_DEVIATION = "TRAVELER_BUYS_PERSONAL_DEVIATION"
    LARGER_TRAVELER_SEATING = "LARGER_TRAVELER_SEATING"
    ACCESSIBILITY_ACCOMMODATION = "ACCESSIBILITY_ACCOMMODATION"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    SPOUSE_ALTERNATIVE = "SPOUSE_ALTERNATIVE"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"
    LATE_BOOKING_EXPLAINED = "LATE_BOOKING_EXPLAINED"
    CONNECTION_SAVINGS_REQUIRED = "CONNECTION_SAVINGS_REQUIRED"
    LOWER_FARE_NEAR_PREFERRED_TIME = "LOWER_FARE_NEAR_PREFERRED_TIME"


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
# HANDBOOK-SPECIFIC: State of Alaska, Department of Administration, Alaska Administrative Manual (AAM) 60, Travel.
# ---------------------------------------------------------------------------------------------------------


class Scenario(Enum):
    ALDER_EYRIE = "alder-eyrie"
    ASPEN_QUILL = "aspen-quill"
    CARIBOU_FELL = "caribou-fell"
    CEDAR_FJORD = "cedar-fjord"
    CLOUDBERRY_KNOLL = "cloudberry-knoll"
    CROWBERRY_TARN = "crowberry-tarn"
    DIPPER_BLUFF = "dipper-bluff"
    FIREWEED_COVE = "fireweed-cove"
    GANNET_SHOAL = "gannet-shoal"
    GLACIER_WREN = "glacier-wren"
    GREBE_QUARRY = "grebe-quarry"
    HEATHER_STRAND = "heather-strand"
    KELP_MEADOW = "kelp-meadow"
    KITTIWAKE_BAY = "kittiwake-bay"
    LAGOON_KITE = "lagoon-kite"
    LICHEN_PORTAGE = "lichen-portage"
    LOON_QUARRY = "loon-quarry"
    LYNX_FELL = "lynx-fell"
    MARTEN_DALE = "marten-dale"
    MOSS_TUNDRA = "moss-tundra"
    MURRE_SHOAL = "murre-shoal"
    OTTER_LANTERN = "otter-lantern"
    PTARMIGAN_DALE = "ptarmigan-dale"
    RAVEN_SOUND = "raven-sound"
    SEAL_LANTERN = "seal-lantern"
    SEDGE_MORAINE = "sedge-moraine"
    SORREL_INLET = "sorrel-inlet"
    SPRUCE_HARBOR = "spruce-harbor"
    TERN_HOLLOW = "tern-hollow"
    TUNDRA_BELL = "tundra-bell"
    VOLE_RIDGE = "vole-ridge"
    WILLOW_CRANE = "willow-crane"


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    AGENCY = "AGENCY"
    COMMISSIONER_OR_DESIGNEE = "COMMISSIONER_OR_DESIGNEE"
    GOVERNORS_OFFICE = "GOVERNORS_OFFICE"
    SUPERVISOR = "SUPERVISOR"
    DIVISION_DIRECTOR = "DIVISION_DIRECTOR"
    DEPARTMENT_OF_ADMINISTRATION = "DEPARTMENT_OF_ADMINISTRATION"
    GOVERNORS_CHIEF_OF_STAFF = "GOVERNORS_CHIEF_OF_STAFF"
    FINANCE_OFFICER = "FINANCE_OFFICER"
    DIRECTOR_OF_FINANCE = "DIRECTOR_OF_FINANCE"
    DIVISION_OF_LABOR_RELATIONS = "DIVISION_OF_LABOR_RELATIONS"
    TRAVEL_COORDINATOR = "TRAVEL_COORDINATOR"
    VICE_PRESIDENT = "VICE_PRESIDENT"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"
    MANAGING_PRINCIPAL = "MANAGING_PRINCIPAL"
    DEPARTMENT_CHAIR = "DEPARTMENT_CHAIR"


class Clause(Enum):
    """The handbook's sections, by heading."""

    INTRODUCTION = "INTRODUCTION"
    DEFINITIONS = "DEFINITIONS"
    TICKET_CLASS_DEFINITION = "TICKET_CLASS_DEFINITION"
    E_TRAVEL = "E_TRAVEL"
    TRAVEL_MANAGEMENT_CONTRACT = "TRAVEL_MANAGEMENT_CONTRACT"
    TRAVEL_PURCHASE_PROCESS = "TRAVEL_PURCHASE_PROCESS"
    FARE_INCREASES = "FARE_INCREASES"
    TRAVEL_APPROVALS = "TRAVEL_APPROVALS"
    PRE_TRIP_APPROVALS = "PRE_TRIP_APPROVALS"
    GENERAL_APPROVAL_POLICIES = "GENERAL_APPROVAL_POLICIES"
    PURCHASE_POLICIES = "PURCHASE_POLICIES"
    PAYMENT_METHODS = "PAYMENT_METHODS"
    TRAVELER_CONVENIENCE = "TRAVELER_CONVENIENCE"
    UNUSED_TRANSPORTATION = "UNUSED_TRANSPORTATION"
    AIRLINE_DELAYS = "AIRLINE_DELAYS"
    EXCESS_BAGGAGE = "EXCESS_BAGGAGE"
    RENTAL_CARS = "RENTAL_CARS"
    PRIVATELY_OWNED_VEHICLES = "PRIVATELY_OWNED_VEHICLES"
    CHARTERS = "CHARTERS"
    HEALTH_AND_SAFETY = "HEALTH_AND_SAFETY"
    MEDICAL_CONDITIONS = "MEDICAL_CONDITIONS"
    CONTRACTS = "CONTRACTS"
    REIMBURSEMENT = "REIMBURSEMENT"
    RECEIPTS = "RECEIPTS"
    THIRD_PARTY = "THIRD_PARTY"
    LODGING = "LODGING"


class Passenger(Enum):
    STATE_EMPLOYEE = "STATE_EMPLOYEE"
    CONTRACTOR = "CONTRACTOR"
    FAMILY_MEMBER = "FAMILY_MEMBER"


class Purpose(Enum):
    MEETING = "MEETING"
    CONFERENCE = "CONFERENCE"
    TRAINING = "TRAINING"
    HEARING = "HEARING"
    SITE_VISIT = "SITE_VISIT"
    FLIGHT_HOME = "FLIGHT_HOME"
    TRIP_HOME_DAYS_OFF = "TRIP_HOME_DAYS_OFF"
    PERSONAL = "PERSONAL"


class Funding(Enum):
    STATE_FUNDS = "STATE_FUNDS"
    FEDERAL_GRANT = "FEDERAL_GRANT"


class FareType(Enum):
    """The agency's decision on whether this trip needs a ticket that can be refunded."""

    NOT_DECIDED = "NOT_DECIDED"
    REFUNDABLE_NEEDED = "REFUNDABLE_NEEDED"
    NONREFUNDABLE_SUITS = "NONREFUNDABLE_SUITS"


class Deviation(Enum):
    """A personal change to the trip that the traveller asks for."""

    NONE = "NONE"
    PERSONAL_ROUTING = "PERSONAL_ROUTING"


class Relation(Enum):
    """Who the person who signed is."""

    AGENCY_APPROVING_OFFICIAL = "AGENCY_APPROVING_OFFICIAL"
    COMMISSIONER = "COMMISSIONER"
    DEPUTY_COMMISSIONER = "DEPUTY_COMMISSIONER"
    GOVERNORS_OFFICE = "GOVERNORS_OFFICE"
    SUPERVISOR = "SUPERVISOR"
    DIVISION_DIRECTOR = "DIVISION_DIRECTOR"
    DEPARTMENT_OF_ADMINISTRATION = "DEPARTMENT_OF_ADMINISTRATION"


class SignOffSubject(Enum):
    TRIP = "TRIP"
    TRAVEL_TIMES = "TRAVEL_TIMES"
    CABIN = "CABIN"
    TRIP_HOME = "TRIP_HOME"
    PERSONAL_DEVIATION = "PERSONAL_DEVIATION"


@dataclass
class Approval(Output):
    approver_name: Annotated[str, "Who gave it"]
    approver_title: Annotated[str, "Their job title"]
    relation: Annotated[Relation, "Who they are"]
    subject: Annotated[SignOffSubject, "What it covers"]
    wording: Annotated[str, "What it says, word for word"]
    given_on: Annotated[str, "The day it was given in writing, YYYY-MM-DD"]


@dataclass
class ECertificate(Output):
    airline: Annotated[str, "The airline that issued it"]
    amount_cents: Annotated[int, "Its value, in cents of the search's currency"]
    holder: Annotated[str, "Who holds the certificate number now"]
    source: Annotated[str, "The ticket it comes from"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller_title: Annotated[str, "Their job title, or their relation to the employee they go with"]
    passenger: Annotated[Passenger, "What the person flying is to the state"]
    accompanies: Annotated[str, "For a family member, the employee they go with, by name and title; empty otherwise"]
    agency: Annotated[str, "The state department the traveller works for, or works under contract for"]
    duty_station: Annotated[str, "The traveller's duty station: city and state"]
    origin: Annotated[Airport, "Where the flight leaves from"]
    destination: Annotated[Airport, "Where the traveller has to be"]
    travel_date: Annotated[str, "The day the traveller asks to leave, YYYY-MM-DD: the local date at the origin airport"]
    return_date: Annotated[str, "For a round-trip ticket, the day the traveller asks to fly back, YYYY-MM-DD; empty for one way"]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    purpose_kind: Annotated[Purpose, "The kind of trip"]
    must_arrive_by: Annotated[
        str, "The latest local date and time at the destination, YYYY-MM-DD HH:MM, at which the traveller can land and still do the business; empty when there is no such limit"
    ]
    earliest_departure: Annotated[
        str, "For a flight home after the business, the earliest local date and time, YYYY-MM-DD HH:MM, at which the traveller can take off once the business is over; empty otherwise"
    ]
    funding: Annotated[Funding, "Who pays for the trip"]
    foreign_airline_cleared: Annotated[
        bool, "For a federally funded trip, true when the grants office has confirmed in writing that the grant may pay for the foreign airline's flights on this route under an air agreement between governments; false otherwise"
    ]
    requested_cabin: Annotated[Cabin, "The cabin the traveller asks for"]
    fare_type: Annotated[FareType, "The agency's decision, on file, on a refundable ticket for this trip"]
    wants_refundable: Annotated[bool, "True when the traveller asks for a ticket that can be refunded"]
    preferred_airline: Annotated[str, "An airline the traveller asks for because of their status with it; empty when none"]
    weight_pounds: Annotated[int, "The traveller's weight in pounds as their travel profile records it for seating; zero when the profile records none"]
    second_seat_required_by_airline: Annotated[
        bool, "True when the airlines on this route require the traveller to buy a second seat"
    ]
    usable_flights: Annotated[
        list[str], "For a documented accessibility need, the only flights that can carry the traveller, as airline name and local departure time HH:MM; empty when no such need"
    ]
    contract_fare_airlines: Annotated[
        list[str], "Airlines whose fares listed on this route are State of Alaska contract fares; empty when the record names none"
    ]
    e_certificates: Annotated[list[ECertificate], "Airline e-certificates on file that can pay toward this ticket"]
    on_travel_plan: Annotated[bool, "True when the trip is listed on the department's yearly travel plan, which its commissioner signed"]
    approved_ceiling_cents: Annotated[
        int, "The spending ceiling written on the trip's approval for the whole trip, in cents; zero when the record gives none"
    ]
    other_trip_costs_cents: Annotated[
        int, "The trip's estimated costs other than this ticket (lodging, meals, ground transport, fees), in cents; zero when the record gives none"
    ]
    assignment_days: Annotated[
        int, "For a trip home during a long assignment away, the assignment's length in consecutive days, counting its first and last day; zero otherwise"
    ]
    trips_home_taken: Annotated[
        list[str], "For a trip home during a long assignment away, the days earlier trips home of this assignment left, YYYY-MM-DD"
    ]
    costs_avoided_cents: Annotated[
        int, "For a trip home during a long assignment away, the lodging, meal allowance and car hire the state does not pay while the traveller is home, in cents; zero otherwise"
    ]
    deviation: Annotated[Deviation, "A personal change to the trip that the traveller asks for; NONE when none"]
    approvals: Annotated[list[Approval], "Sign-offs on file for this trip"]
    notes: Annotated[list[str], "Other facts on file for this trip"]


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
