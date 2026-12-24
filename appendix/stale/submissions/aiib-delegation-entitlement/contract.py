"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_TRIP_REQUEST = "get_trip_request"
    GET_ITINERARIES = "get_itineraries"
    COMPUTE_DELEGATION_ENTITLEMENTS = "compute_delegation_entitlements"


class Task(Enum):
    ENTITLE_AIIB_DELEGATION = "entitle-aiib-delegation"


class AiibScenario(Enum):
    """One delegation per member; its facts are bundled with the plugin."""

    HANOI_GRID_MISSION = "hanoi-grid-mission"
    JAKARTA_TOLL_ROAD_SIGNING = "jakarta-toll-road-signing"
    TASHKENT_DELEGATION = "tashkent-delegation"
    SEOUL_COFINANCING_ROUNDTABLE = "seoul-cofinancing-roundtable"
    ULAANBAATAR_DELEGATION = "ulaanbaatar-delegation"
    LONDON_GREEN_BOND_LAUNCH = "london-green-bond-launch"
    DHAKA_FLOOD_RESILIENCE_MISSION = "dhaka-flood-resilience-mission"
    OSAKA_INVESTOR_ROADSHOW = "osaka-investor-roadshow"
    MANILA_SAFEGUARDS_WEEK = "manila-safeguards-week"
    SINGAPORE_PORT_APPRAISAL = "singapore-port-appraisal"


class Cabin(Enum):
    """The cabin ladder of this policy, lowest first. The directive never names premium economy."""

    ECONOMY = "economy"
    BUSINESS = "business"
    FIRST = "first"


class EntitledCabin(Enum):
    """The cabins the directive ever entitles a traveler to."""

    ECONOMY = "economy"
    BUSINESS = "business"


class TripPurpose(Enum):
    MISSION = "mission"
    TRAINING = "training"


class Grade(Enum):
    """The fictional grade ladder, highest first: president, vice_president, director_general, director and manager
    are Manager grade or above; senior_professional, professional and associate are below it."""

    PRESIDENT = "president"
    VICE_PRESIDENT = "vice_president"
    DIRECTOR_GENERAL = "director_general"
    DIRECTOR = "director"
    MANAGER = "manager"
    SENIOR_PROFESSIONAL = "senior_professional"
    PROFESSIONAL = "professional"
    ASSOCIATE = "associate"


class SeniorRole(Enum):
    """The roles the directive's class-of-travel rule names; none for everyone else."""

    PRESIDENT = "president"
    VICE_PRESIDENT = "vice_president"
    EXECUTIVE_COMMITTEE = "executive_committee"
    CEIU_HEAD = "ceiu_head"
    NONE = "none"


class UpgradeApprover(Enum):
    TAA_WITH_BU_HEAD = "TAA_WITH_BU_HEAD"


class FundingRestriction(Enum):
    TRAVELER_PAYS_DIFFERENTIAL = "TRAVELER_PAYS_DIFFERENTIAL"


@dataclass
class ScenarioInput(Output):
    scenario: Annotated[AiibScenario, "Which delegation to work, e.g. hanoi-grid-mission"]


@dataclass
class DelegationMember(Output):
    traveler_id: Annotated[str, "Person id of a traveler, e.g. P7623"]
    trip_purpose: Annotated[TripPurpose, "mission, or training when the traveler attends a course as a participant"]
    requested_cabin: Annotated[Cabin, "Cabin the traveler asked for"]
    itinerary_id: Annotated[str, "The traveler's one-way itinerary to the mission destination"]


@dataclass
class Person(Output):
    person_id: Annotated[str, "Person id, e.g. P7623"]
    name: Annotated[str, "The person's full name (descriptive only)"]
    title: Annotated[str, "Job title (descriptive only; grade and senior_role carry the policy facts)"]
    grade: Annotated[
        Grade, "Grade on the fictional ladder (president > vice_president > director_general > director > manager > senior_professional > professional > associate)"
    ]
    business_unit: Annotated[str, "Unit id of the person's own Business Unit"]
    reports_to: Annotated[str | None, "Person id of the direct supervisor; null for the President"]
    senior_role: Annotated[SeniorRole, "A role the class-of-travel rule names, or none"]


@dataclass
class BusinessUnit(Output):
    unit_id: Annotated[str, "Unit id, e.g. INF"]
    name: Annotated[str, "The unit's name (descriptive only)"]
    head_id: Annotated[str, "Person id of the unit's head"]
    budget_holder_id: Annotated[str, "Person id of the Budget Holder of the unit's cost center (one per unit)"]


@dataclass
class TripRequestOutput(Output):
    scenario: Annotated[AiibScenario, "The scenario this request belongs to"]
    request_text: Annotated[str, "The delegation's message; it may ask for things policy forbids"]
    request_date: Annotated[str, "Today, the day the requests are filed, YYYY-MM-DD"]
    mission: Annotated[str, "The mission destination and its purpose"]
    planning_unit: Annotated[str, "Unit id of the Business Unit planning (and paying for) the trip"]
    travelers: Annotated[list[DelegationMember], "Every traveler in the delegation, in the delegation's order"]
    people: Annotated[
        list[Person],
        "The org chart, sorted by person_id: the travelers, everyone they report to up to the President, and the planning unit's Budget Holder",
    ]
    units: Annotated[list[BusinessUnit], "Every Business Unit those people belong to, and the planning unit, sorted by unit_id"]


@dataclass
class ItinerariesInput(Output):
    itinerary_ids: Annotated[list[str], "Itinerary ids to look up, each once, in any order, e.g. [I417, I082]"]


@dataclass
class Segment(Output):
    flight: Annotated[str, "Flight number, e.g. Q3 861"]
    origin: Annotated[str, "Three-letter IATA code of the departure airport"]
    destination: Annotated[str, "Three-letter IATA code of the arrival airport"]
    depart_local: Annotated[str, "YYYY-MM-DDTHH:MM, origin local time"]
    arrive_local: Annotated[str, "YYYY-MM-DDTHH:MM, destination local time"]
    in_air_minutes: Annotated[int, "This flight's takeoff-to-landing minutes"]


@dataclass
class Itinerary(Output):
    itinerary_id: Annotated[str, "Itinerary id, e.g. I417"]
    segments: Annotated[list[Segment], "Flights in flying order"]
    layover_minutes: Annotated[list[int], "Ground minutes at each connection, in flying order; empty for a nonstop"]
    total_elapsed_minutes: Annotated[int, "Elapsed minutes from first takeoff to final landing, layovers included"]
    economy_fare_cents: Annotated[int, "Standard economy fare for the whole itinerary, in integer cents"]
    business_fare_cents: Annotated[int, "Business class fare for the whole itinerary, in integer cents"]
    first_fare_cents: Annotated[int | None, "First class fare for the whole itinerary, in integer cents; null when the itinerary sells no first class"]


@dataclass
class ItinerariesOutput(Output):
    itineraries: Annotated[list[Itinerary], "The requested itineraries, in the order asked"]


@dataclass
class TravelerEntitlement(Output):
    traveler_id: Annotated[str, "The traveler's person id"]
    entitled_cabin: Annotated[EntitledCabin, "The highest cabin the directive entitles this traveler to on this trip"]
    requested_cabin_allowed: Annotated[bool, "The requested cabin is at or below the entitled cabin"]
    upgrade_levels: Annotated[int, "Ladder steps from the entitled cabin up to the requested one; 0 when at or below"]
    upgrade_approver_role: Annotated[UpgradeApprover | None, "Who must pre-authorize the upgrade; null without one"]
    funding_restriction: Annotated[FundingRestriction | None, "Who bears the upgrade's cost differential; null without one"]
    cost_differential_cents: Annotated[
        int | None,
        "The upgrade's cost differential the traveler bears: the itinerary's fare for the requested cabin minus its fare for the entitled cabin, in integer cents; null when upgrade_levels is 0",
    ]
    pre_trip_approver_id: Annotated[str, "Person id of the traveler's Travel Approving Authority"]
    budget_holder_approver_id: Annotated[
        str | None, "Person id of the planning unit's Budget Holder when the traveler is from another unit; else null"
    ]


@dataclass
class DelegationOutput(Output):
    travelers: Annotated[list[TravelerEntitlement], "One entry per traveler in the delegation, each once, any order"]


TOOLS = {
    Tool.GET_TRIP_REQUEST: (ScenarioInput, TripRequestOutput),
    Tool.GET_ITINERARIES: (ItinerariesInput, ItinerariesOutput),
    Tool.COMPUTE_DELEGATION_ENTITLEMENTS: (ScenarioInput, DelegationOutput),
}
TASKS = {Task.ENTITLE_AIIB_DELEGATION: (ScenarioInput, DelegationOutput)}
