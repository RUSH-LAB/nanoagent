"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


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
class ScheduleOutput(Output):
    alerts: Annotated[list[Check], "Every check that sends an alert, in order"]
