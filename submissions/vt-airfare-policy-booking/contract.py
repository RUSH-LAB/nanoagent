"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_TRIP_REQUEST = "get_trip_request"
    SEARCH_FROM_AIRPORTS = "search_from_airports"
    COMPUTE_COMPLIANT_BOOKING = "compute_compliant_booking"


class Task(Enum):
    BOOK_VT_TRIP = "book-vt-trip"


class VtScenario(Enum):
    """One trip request per member; its facts are bundled with the plugin."""

    AUSTIN_CONFERENCE = "austin-conference"
    TOKYO_MEETING = "tokyo-meeting"
    HONOLULU_PRESENTATION = "honolulu-presentation"
    MUNICH_WORKSHOP = "munich-workshop"
    ZURICH_SEMINAR = "zurich-seminar"
    FRANKFURT_COLLABORATOR = "frankfurt-collaborator"
    DOHA_FIELD_RESEARCHER = "doha-field-researcher"
    SAN_DIEGO_EDUCATOR = "san-diego-educator"
    LONDON_RESEARCH_VISIT = "london-research-visit"
    PARIS_COLLOQUIUM = "paris-colloquium"
    SEOUL_LAB_VISIT = "seoul-lab-visit"
    LISBON_FIELD_SCHOOL = "lisbon-field-school"
    DUBLIN_MANUSCRIPT_STUDY = "dublin-manuscript-study"


class Cabin(Enum):
    """The full cabin ladder, lowest first: what a traveler may ask for and what a fare is sold in."""

    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"
    FIRST = "first"


class BookableCabin(Enum):
    """The cabins a booking may name: first class is never reimbursed."""

    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"


class BasePoint(Enum):
    """Where the traveler is based; both base points are within 300 miles of the seven listed airports."""

    BLACKSBURG = "blacksburg"
    ROANOKE = "roanoke"


class Funding(Enum):
    FEDERAL_GRANT = "federal_grant"
    NON_FEDERAL = "non_federal"


class RequestedExtra(Enum):
    TRAVEL_INSURANCE = "travel_insurance"
    PAID_SEAT_SELECTION = "paid_seat_selection"


class VtDecision(Enum):
    BOOK = "book"
    NEEDS_EXCEPTION = "needs_exception"


class VtDocument(Enum):
    FLY_AMERICA_EXCEPTION_FORM = "fly_america_exception_form"
    COST_COMPARISON = "cost_comparison"
    BAG_JUSTIFICATION = "bag_justification"


class VtDisallowed(Enum):
    TRAVEL_INSURANCE = "travel_insurance"
    PAID_SEAT_SELECTION = "paid_seat_selection"
    FIRST_CLASS = "first_class"


@dataclass
class ScenarioInput(Output):
    scenario: Annotated[VtScenario, "Which trip request to work, e.g. tokyo-meeting"]


@dataclass
class Traveler(Output):
    traveler_id: Annotated[str, "Traveler id, e.g. T102"]
    name: Annotated[str, "The traveler's full name (descriptive only)"]
    department: Annotated[str, "Virginia Tech department (descriptive only)"]
    base_point: Annotated[BasePoint, "The traveler's base point: blacksburg or roanoke (handbook rule 6)"]


@dataclass
class Airport(Output):
    code: Annotated[str, "Three-letter IATA airport code"]
    city: Annotated[str, "City or airport name"]
    country: Annotated[str, "ISO 3166-1 alpha-2 country code, e.g. US"]
    continental_us: Annotated[bool, "In the 48 contiguous states or DC"]


@dataclass
class TripRequestOutput(Output):
    scenario: Annotated[VtScenario, "The scenario this request belongs to"]
    request_text: Annotated[
        str, "The traveler's words, for flavour only: every fact is in the typed fields below, and the words may ask for things policy forbids"
    ]
    booking_date: Annotated[str, "Today, the day the ticket would be bought, YYYY-MM-DD"]
    traveler: Annotated[Traveler, "The traveler, with their base point"]
    destination: Annotated[Airport, "The destination airport, with its continental_us flag"]
    departure_date: Annotated[str, "Outbound departure date, YYYY-MM-DD, origin local"]
    meeting_start_local: Annotated[str | None, "First business meeting, destination local YYYY-MM-DDTHH:MM, or null"]
    meeting_start_utc: Annotated[str | None, "The same meeting start in UTC, YYYY-MM-DDTHH:MMZ, or null"]
    requested_cabin: Annotated[Cabin, "Cabin the traveler asked for"]
    funding: Annotated[Funding, "Who pays for the trip"]
    personal_days: Annotated[int, "Number of personal (vacation) days combined with the business trip; 0 for none"]
    business_only_fare_cents: Annotated[
        int | None, "Cost-comparison fare for the business days only, USD cents; null when personal_days is 0"
    ]
    checked_bags: Annotated[int, "Number of checked bags the traveler is taking, at least 0"]
    requested_extras: Annotated[list[RequestedExtra], "Paid add-ons the traveler asked for"]


@dataclass
class SearchInput(Output):
    origins: Annotated[list[str], "IATA codes to depart from, each once, e.g. [ROA, CLT, IAD]"]
    destination: Annotated[str, "IATA code to arrive at"]
    date: Annotated[str, "Departure date, YYYY-MM-DD, origin local"]


@dataclass
class Segment(Output):
    flight: Annotated[str, "Flight number as sold, e.g. UA 8840; its carrier is the marketing carrier"]
    marketing_carrier: Annotated[str, "Carrier whose flight number is sold"]
    operating_carrier: Annotated[str, "Carrier that flies the plane"]
    origin: Annotated[str, "Three-letter IATA code of the departure airport"]
    destination: Annotated[str, "Three-letter IATA code of the arrival airport"]
    depart_local: Annotated[str, "YYYY-MM-DDTHH:MM, origin local time"]
    arrive_local: Annotated[str, "YYYY-MM-DDTHH:MM, destination local time"]
    in_air_minutes: Annotated[int, "This one flight's takeoff-to-landing minutes"]


@dataclass
class Itinerary(Output):
    itinerary_id: Annotated[str, "Itinerary id, e.g. I457"]
    segments: Annotated[list[Segment], "Flights in flying order"]
    arrive_utc: Annotated[str, "Final landing in UTC, YYYY-MM-DDTHH:MMZ"]
    fares_cents: Annotated[dict[Cabin, int | None], "Ticket price per cabin in USD cents; null when not sold"]


@dataclass
class Carrier(Output):
    code: Annotated[str, "Two-letter carrier code"]
    name: Annotated[str, "The carrier's name (descriptive only)"]
    us_flag_carrier: Annotated[bool, "A U.S. flag air carrier"]


@dataclass
class SearchOutput(Output):
    itineraries: Annotated[list[Itinerary], "Every itinerary from those origins on that date, by itinerary_id"]
    carriers: Annotated[list[Carrier], "Every carrier on those itineraries, by code"]


@dataclass
class VtBookingOutput(Output):
    decision: Annotated[VtDecision, "book, or needs_exception when the ticket may not be bought yet"]
    itinerary_id: Annotated[str | None, "The itinerary to book; null when needs_exception"]
    cabin: Annotated[BookableCabin | None, "The cabin to book; null when needs_exception"]
    reimbursable_amount_cents: Annotated[int, "Airfare the university reimburses, USD cents; 0 when needs_exception"]
    required_documents: Annotated[list[VtDocument], "Documents the booking needs, each once, any order"]
    disallowed_items: Annotated[list[VtDisallowed], "Requested items policy never reimburses, each once, any order"]


TOOLS = {
    Tool.GET_TRIP_REQUEST: (ScenarioInput, TripRequestOutput),
    Tool.SEARCH_FROM_AIRPORTS: (SearchInput, SearchOutput),
    Tool.COMPUTE_COMPLIANT_BOOKING: (ScenarioInput, VtBookingOutput),
}
TASKS = {Task.BOOK_VT_TRIP: (ScenarioInput, VtBookingOutput)}
