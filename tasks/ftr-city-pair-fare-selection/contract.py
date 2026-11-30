"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_TRIP_REQUEST = "get_trip_request"
    LOOKUP_CITY_PAIR = "lookup_city_pair"
    COMPUTE_FEDERAL_BOOKING = "compute_federal_booking"


class Task(Enum):
    BOOK_FEDERAL_FARE = "book-federal-fare"


class FtrScenario(Enum):
    """One trip request per member; its facts are bundled with the plugin."""

    CHICAGO_REVIEW = "chicago-review"
    ATLANTA_SITE_VISIT = "atlanta-site-visit"
    ATLANTA_HILL_BRIEFING = "atlanta-hill-briefing"
    BOSTON_MODERNIZATION_LEAD = "boston-modernization-lead"
    BOSTON_RECORDS_CONFERENCE = "boston-records-conference"
    BOSTON_CLIMATE_MEETING = "boston-climate-meeting"
    LONDON_BRIEFING = "london-briefing"
    FRANKFURT_CONSULTATION = "frankfurt-consultation"
    TOKYO_NEGOTIATION = "tokyo-negotiation"
    CATANIA_PORT_VISIT = "catania-port-visit"
    BOULDER_INSTRUMENT_REVIEW = "boulder-instrument-review"
    BOULDER_CALIBRATION_CHECK = "boulder-calibration-check"
    DENVER_WATER_WORKSHOP = "denver-water-workshop"
    DENVER_SURVEY_MEETING = "denver-survey-meeting"
    LONDON_STANDARDS_MEETING = "london-standards-meeting"
    TOKYO_FISHERIES_TALKS = "tokyo-fisheries-talks"
    TOKYO_STANDARDS_SESSION = "tokyo-standards-session"
    HONOLULU_REEF_SURVEY = "honolulu-reef-survey"
    BOULDER_SENSOR_AUDIT = "boulder-sensor-audit"
    DENVER_BASIN_BRIEFING = "denver-basin-briefing"
    DENVER_FORECAST_EXCHANGE = "denver-forecast-exchange"
    DENVER_AQUIFER_PANEL = "denver-aquifer-panel"


class EmployerType(Enum):
    """Who employs the traveler, which decides whether contract City Pair fares may be used (handbook C2)."""

    FEDERAL_CIVILIAN = "federal_civilian"
    CONTRACTOR = "contractor"
    DC_GOVERNMENT = "dc_government"
    DC_COURTS = "dc_courts"


class Cabin(Enum):
    """The full cabin ladder, lowest first: what a traveler may ask for."""

    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"
    FIRST = "first"


class AuthorizedCabin(Enum):
    """The cabins the time rule can authorize, lowest first (first class is out of scope)."""

    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"


class FareType(Enum):
    """The fare booked: a contract City Pair fare (_CA, YCA, _CP premium economy, _CB business) or a
    non-contract public fare."""

    CA = "_CA"
    YCA = "YCA"
    CP = "_CP"
    CB = "_CB"
    NON_CONTRACT = "non_contract"


class FtrDecision(Enum):
    USE_CONTRACT_FARE = "use_contract_fare"
    USE_NON_CONTRACT_FARE = "use_non_contract_fare"
    NOT_ELIGIBLE = "not_eligible"


class LookupStatus(Enum):
    """Whether the snapshot holds the route: a contract City Pair, or none."""

    CONTRACT_PAIR = "contract_pair"
    NOT_A_CONTRACT_PAIR = "not_a_contract_pair"


@dataclass
class ScenarioInput(Output):
    scenario: Annotated[FtrScenario, "Which trip request to work, e.g. chicago-review"]


@dataclass
class Traveler(Output):
    traveler_id: Annotated[str, "Traveler id, e.g. E5103"]
    name: Annotated[str, "The traveler's full name (descriptive only)"]
    agency: Annotated[str, "The traveler's employer or office (descriptive only; employer_type carries the fact)"]
    employer_type: Annotated[EmployerType, "Who employs the traveler (handbook C2)"]


@dataclass
class Endpoint(Output):
    code: Annotated[str, "Three-letter IATA airport code, e.g. DCA"]
    city_code: Annotated[str, "Three-letter IATA city code covering the city's airports, e.g. WAS for DCA, IAD, BWI"]
    city: Annotated[str, "City and airport name (descriptive only)"]
    country: Annotated[str, "ISO 3166-1 alpha-2 country code, e.g. US"]
    conus: Annotated[bool, "In the 48 contiguous states or DC; false means OCONUS"]


@dataclass
class Segment(Output):
    flight: Annotated[str, "Flight number as sold, e.g. UA 881"]
    origin: Annotated[str, "Three-letter IATA code of the departure airport"]
    destination: Annotated[str, "Three-letter IATA code of the arrival airport"]
    depart_local: Annotated[str, "Scheduled departure, origin local time, YYYY-MM-DDTHH:MM"]
    arrive_local: Annotated[str, "Scheduled arrival, destination local time, YYYY-MM-DDTHH:MM"]
    in_air_minutes: Annotated[int, "This one flight's scheduled takeoff-to-landing minutes"]


@dataclass
class PublicFareOffer(Output):
    carrier: Annotated[str, "Two-letter code of the non-contract carrier selling the fare"]
    carrier_name: Annotated[str, "The carrier's name (descriptive only)"]
    fare_cents: Annotated[int, "The offered one-way economy fare, USD cents"]
    restricted_to_government: Annotated[
        bool, "True for a fare sold only to government travelers on official business (YDG, MDG, QDG, VDG and similar)"
    ]
    added_trip_costs_cents: Annotated[
        int, "Lodging, meals and other trip costs the offer's schedule adds over the contract flight's, USD cents; 0 when none"
    ]


@dataclass
class PerDiemFacts(Output):
    location: Annotated[str, "The per diem (TDY) location at the destination (descriptive only)"]
    mie_rate_cents: Annotated[
        int | None, "FY2027 M&IE rate per full day at that location, USD cents; null for an OCONUS location (no rate bundled)"
    ]
    travel_status_start_local: Annotated[str, "When travel status begins, home local time, YYYY-MM-DDTHH:MM"]
    travel_status_end_local: Annotated[str, "When travel status ends on return, home local time, YYYY-MM-DDTHH:MM"]
    travel_status_minutes: Annotated[int, "Minutes in travel status from start to end"]
    calendar_days: Annotated[int, "Calendar days touched by travel status, first and last included, at least 1"]


@dataclass
class TripRequestOutput(Output):
    scenario: Annotated[FtrScenario, "The scenario this request belongs to"]
    request_text: Annotated[
        str, "The traveler's words, for flavour only: every fact is in the typed fields below, and the words may ask for things policy forbids"
    ]
    traveler: Annotated[Traveler, "The traveler, with their employer type"]
    origin: Annotated[Endpoint, "Where the one-way outbound trip starts"]
    destination: Annotated[Endpoint, "Where the outbound trip ends; also the per diem location's city"]
    travel_date: Annotated[str, "Outbound departure date, origin local, YYYY-MM-DD; picks the award in effect"]
    requested_cabin: Annotated[Cabin, "Cabin the traveler asked for"]
    segments: Annotated[list[Segment], "The outbound flights in flying order"]
    scheduled_journey_minutes: Annotated[
        int, "Scheduled minutes from the first departure to the last arrival, stopovers and changes of planes included"
    ]
    ca_seats_available: Annotated[bool, "Whether capacity-controlled _CA seats are available on the contract flight"]
    public_fare_offer: Annotated[PublicFareOffer | None, "A non-contract carrier's fare on the same trip; null when none is offered"]
    per_diem: Annotated[PerDiemFacts, "The M&IE location, its rate and the travel-status times"]


@dataclass
class CityPairInput(Output):
    origin: Annotated[str, "One end of the route: a three-letter IATA airport or city code in capitals, e.g. ORD or WAS"]
    destination: Annotated[str, "The other end, a different three-letter code; the order of the two does not matter"]


@dataclass
class CityPairAward(Output):
    item_num: Annotated[int, "GSA's ITEM_NUM for the award row (not unique: a carrier change mid-year repeats it)"]
    airline: Annotated[str, "Two-letter code of the contract carrier (CSV AIRLINE_ABBREV)"]
    yca_fare_cents: Annotated[int, "Unrestricted coach contract fare YCA, one-way, USD cents (CSV YCA_FARE x 100)"]
    ca_fare_cents: Annotated[
        int | None, "Capacity-controlled coach fare _CA, one-way, USD cents (CSV _CA_FARE x 100); null when not awarded (CSV 0)"
    ]
    cp_fare_cents: Annotated[
        int | None, "Premium economy contract fare _CP, one-way, USD cents (CSV _CP_FARE x 100); null when not awarded (CSV 0)"
    ]
    business_fare_cents: Annotated[
        int | None, "Business contract fare _CB, one-way, USD cents (CSV BUSINESS_FARE x 100); null when not awarded (CSV 0)"
    ]
    effective_date: Annotated[str, "First travel date the award covers, YYYY-MM-DD, inclusive"]
    expiration_date: Annotated[str, "Last travel date the award covers, YYYY-MM-DD, inclusive"]


@dataclass
class CityPairOutput(Output):
    status: Annotated[LookupStatus, "contract_pair when the snapshot holds the route, else not_a_contract_pair"]
    route_key: Annotated[str, "The two codes in alphabetical order joined by '-', e.g. DCA-ORD for ORD to DCA"]
    snapshot_date: Annotated[str, "The day the bundled GSA FY2027 awards snapshot was taken, YYYY-MM-DD"]
    awards: Annotated[list[CityPairAward], "Every award row of the route, by effective_date then airline; empty when not_a_contract_pair"]


@dataclass
class FtrBookingOutput(Output):
    decision: Annotated[FtrDecision, "use_contract_fare, use_non_contract_fare (exception C8) or not_eligible (C2)"]
    carrier: Annotated[str | None, "Two-letter code of the carrier whose fare is booked; null when not_eligible"]
    fare_type: Annotated[FareType | None, "The fare booked; null when not_eligible"]
    fare_cents: Annotated[int, "The booked one-way outbound fare, USD cents; 0 when not_eligible"]
    max_authorizable_cabin: Annotated[
        AuthorizedCabin | None, "The highest cabin the time rule (C5) allows for this trip; null when not_eligible"
    ]
    mie_total_cents: Annotated[
        int | None, "Total M&IE for the trip under C9, USD cents; null when not_eligible or the location is OCONUS"
    ]


TOOLS = {
    Tool.GET_TRIP_REQUEST: (ScenarioInput, TripRequestOutput),
    Tool.LOOKUP_CITY_PAIR: (CityPairInput, CityPairOutput),
    Tool.COMPUTE_FEDERAL_BOOKING: (ScenarioInput, FtrBookingOutput),
}
TASKS = {Task.BOOK_FEDERAL_FARE: (ScenarioInput, FtrBookingOutput)}
