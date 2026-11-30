"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_CHANGES = "pin_changes"
    LIST_EVENTS = "list_events"


class Task(Enum):
    BRIEF_CHANGES = "brief-changes"
    LIST_EVENTS = "list-events"


class Feed(Enum):
    FEED_A = "feed-a"
    FEED_B = "feed-b"


class Team(Enum):
    BAYOU_HERONS = "Bayou Herons"
    CANYON_HAWKS = "Canyon Hawks"
    DELTA_OTTERS = "Delta Otters"
    HARBOR_LYNX = "Harbor Lynx"
    LAKESIDE_CRANES = "Lakeside Cranes"
    PRAIRIE_BISON = "Prairie Bison"
    RIDGE_WOLVES = "Ridge Wolves"
    SUMMIT_FOXES = "Summit Foxes"


class Kind(Enum):
    FINAL = "final"
    POSTPONED = "postponed"
    RESCHEDULED = "rescheduled"
    AVAILABILITY = "availability"


class ScheduleStatus(Enum):
    POSTPONED = "postponed"
    RESCHEDULED = "rescheduled"


class PlayerStatus(Enum):
    OUT = "out"
    QUESTIONABLE = "questionable"
    PROBABLE = "probable"
    AVAILABLE = "available"


FEED = "One of the bundled event feeds of the Gulf Coast Basketball League: feed-a or feed-b"
TEAMS = "The teams the person follows: 1 to 4 distinct team names exactly as the league spells them"
SINCE = "The person's last visit, a UTC time YYYY-MM-DDTHH:MM:SSZ: only events published strictly after it are news"
AT = "When the event was published, a UTC time YYYY-MM-DDTHH:MM:SSZ"
GAME = "The game's id, e.g. g27"


@dataclass
class ChangesInput(Output):
    feed: Annotated[Feed, FEED]
    teams: Annotated[list[Team], TEAMS]
    since: Annotated[str, SINCE]


@dataclass
class Event(Output):
    seq: Annotated[int, "The event's position in the feed, 1 first: a later event supersedes an earlier one about the same game or player"]
    at: Annotated[str, AT]
    kind: Annotated[Kind, "final: a game's final score; postponed or rescheduled: a schedule change; availability: a player's status"]
    game: Annotated[str | None, "The game the event is about (final, postponed, rescheduled); null for an availability event"]
    home: Annotated[Team | None, "The home team of that game; null for an availability event"]
    away: Annotated[Team | None, "The away team of that game; null for an availability event"]
    home_score: Annotated[int | None, "The home team's final points; null unless the event is a final"]
    away_score: Annotated[int | None, "The away team's final points; null unless the event is a final"]
    new_date: Annotated[str | None, "The new day of a rescheduled game, YYYY-MM-DD; null for every other kind"]
    player: Annotated[str | None, "The player of an availability event; null for every other kind"]
    team: Annotated[Team | None, "That player's team; null for every other kind"]
    status: Annotated[PlayerStatus | None, "The player's status; null for every other kind"]


@dataclass
class Final(Output):
    game: Annotated[str, GAME]
    home: Annotated[Team, "The home team"]
    away: Annotated[Team, "The away team"]
    home_score: Annotated[int, "The home team's points, from the latest final for the game"]
    away_score: Annotated[int, "The away team's points, from the latest final for the game"]
    at: Annotated[str, "When that latest final was published"]


@dataclass
class ScheduleChange(Output):
    game: Annotated[str, GAME]
    home: Annotated[Team, "The home team"]
    away: Annotated[Team, "The away team"]
    status: Annotated[ScheduleStatus, "The game's latest schedule status after the visit"]
    new_date: Annotated[str | None, "The new day when rescheduled, YYYY-MM-DD; null when postponed"]
    at: Annotated[str, "When that latest schedule event was published"]


@dataclass
class Availability(Output):
    player: Annotated[str, "The player's name as the feed spells it"]
    team: Annotated[Team, "The player's team"]
    status: Annotated[PlayerStatus, "The player's latest status after the visit"]
    at: Annotated[str, "When that latest status was published"]


@dataclass
class ChangesOutput(Output):
    feed: Annotated[Feed, "The task's feed, as given"]
    teams: Annotated[list[Team], "The task's teams, as given and in the given order"]
    since: Annotated[str, "The task's since, as given"]
    finals: Annotated[list[Final], "One entry per followed game with a final after the visit, ordered by at ascending (earliest first), then by game id; [] for none"]
    schedule_changes: Annotated[
        list[ScheduleChange],
        "One entry per followed game whose latest event after the visit is a schedule change, ordered by at ascending (earliest first), then by game id; [] for none",
    ]
    availability: Annotated[
        list[Availability],
        "One entry per followed player with a status after the visit, ordered by the player field's full text in plain string order (first name first); [] for none",
    ]
    unchanged: Annotated[bool, "true exactly when all three lists are empty"]


@dataclass
class PinChangesOutput(Output):
    feed: Annotated[Feed, FEED]
    teams: Annotated[list[Team], TEAMS]
    since: Annotated[str, SINCE]
    pinned_at: Annotated[str, "When the answer key was pinned, a UTC time YYYY-MM-DDTHH:MM:SSZ: a receipt written earlier is another run's"]
    feed_sha256: Annotated[str, "sha256 of the whole feed, canonical JSON"]
    events: Annotated[list[Event], "Every event of the feed, in feed order, whatever its time or team"]
    finals: Annotated[list[Final], "The finals the rules give"]
    schedule_changes: Annotated[list[ScheduleChange], "The schedule changes the rules give"]
    availability: Annotated[list[Availability], "The availability entries the rules give"]
    unchanged: Annotated[bool, "Whether the rules give no entry at all"]


@dataclass
class EventsInput(Output):
    feed: Annotated[Feed, FEED]
    since: Annotated[str, SINCE]


@dataclass
class EventsOutput(Output):
    feed: Annotated[Feed, FEED]
    since: Annotated[str, SINCE]
    feed_sha256: Annotated[str, "sha256 of the whole feed, canonical JSON"]
    events: Annotated[list[Event], "Every event published strictly after since, about any team, in feed order"]


TOOLS = {
    Tool.PIN_CHANGES: (ChangesInput, PinChangesOutput),
    Tool.LIST_EVENTS: (EventsInput, EventsOutput),
}
TASKS = {
    Task.BRIEF_CHANGES: (ChangesInput, ChangesOutput),
    Task.LIST_EVENTS: (EventsInput, EventsOutput),
}
