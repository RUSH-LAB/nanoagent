"""The student's contract.py types that evaluate_arrival uses, as plain dataclasses. Times are whole seconds."""

from dataclasses import dataclass


@dataclass
class IntersectionSchedule:
    intersection_id: str
    cycle_start: int
    green_seconds: int
    yellow_seconds: int
    red_seconds: int


@dataclass
class VehicleArrival:
    arrival_id: str
    intersection_id: str
    arrival_time: int


@dataclass
class ArrivalEvaluation:
    arrival_id: str
    intersection_id: str
    arrival_time: int
    signal_color: str
    may_cross: bool
    next_crossing_time: int
    wait_seconds: int
