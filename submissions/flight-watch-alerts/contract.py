"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_CHECKS = "list_checks"
    CHECK_RULE = "check_rule"
    ALERT_SCHEDULE = "alert_schedule"


class Task(Enum):
    LIST_CHECKS = "list-checks"
    FIND_ALERTS = "find-alerts"


WATCH_ID = "The fare watch's id, e.g. IAH-JFK-DEC"
TARGET_PRICE = "The target fare in whole US dollars: a check at or below it can alert"
INDEX = "The check's position in the watch's history, counting from 0"
AT = "When the fare was checked, YYYY-MM-DDTHH:MM"
PRICE = "The fare found, in whole US dollars"


@dataclass
class Check(Output):
    index: Annotated[int, INDEX]
    at: Annotated[str, AT]
    price: Annotated[int, PRICE]


@dataclass
class WatchInput(Output):
    watch_id: Annotated[str, WATCH_ID]


@dataclass
class WatchOutput(Output):
    watch_id: Annotated[str, WATCH_ID]
    origin: Annotated[str, "The departure airport's IATA code"]
    destination: Annotated[str, "The arrival airport's IATA code"]
    checks: Annotated[list[Check], "Every fare check, oldest first"]


@dataclass
class RuleInput(Output):
    watch_id: Annotated[str, WATCH_ID]
    target_price: Annotated[int, TARGET_PRICE]
    index: Annotated[int, "The check to judge, counting from 0"]
    last_alert_index: Annotated[
        int, "The last check that alerted since the fare was last above the target, or -1 when none did"
    ]


@dataclass
class RuleOutput(Output):
    index: Annotated[int, INDEX]
    at: Annotated[str, AT]
    price: Annotated[int, PRICE]
    above_target: Annotated[bool, "Whether the fare is above the target, which resets the alert history"]
    alerts: Annotated[bool, "Whether this check sends an alert"]
    reason: Annotated[str, "Which rule decided it"]


@dataclass
class AlertsInput(Output):
    watch_id: Annotated[str, WATCH_ID]
    target_price: Annotated[int, TARGET_PRICE]


@dataclass
class AlertsOutput(Output):
    alert_indexes: Annotated[list[int], "The index of every check that sends an alert, in order"]


@dataclass
class ScheduleOutput(Output):
    alerts: Annotated[list[Check], "Every check that sends an alert, in order"]


TOOLS = {
    Tool.LIST_CHECKS: (WatchInput, WatchOutput),
    Tool.CHECK_RULE: (RuleInput, RuleOutput),
    Tool.ALERT_SCHEDULE: (AlertsInput, ScheduleOutput),
}
TASKS = {
    Task.LIST_CHECKS: (WatchInput, WatchOutput),
    Task.FIND_ALERTS: (AlertsInput, AlertsOutput),
}
