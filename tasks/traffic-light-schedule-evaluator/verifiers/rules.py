"""The student's evaluate_arrival (verifier/rules.py): one arrival against a green-yellow-red repeating cycle."""

from __future__ import annotations

from contract import ArrivalEvaluation, IntersectionSchedule, VehicleArrival


def evaluate_arrival(
    schedule: IntersectionSchedule,
    arrival: VehicleArrival,
) -> ArrivalEvaluation:
    """Evaluate one arrival against a green-yellow-red repeating cycle."""

    cycle_seconds = (
        schedule.green_seconds + schedule.yellow_seconds + schedule.red_seconds
    )
    position = (arrival.arrival_time - schedule.cycle_start) % cycle_seconds

    if position < schedule.green_seconds:
        signal_color = "green"
        next_crossing_time = arrival.arrival_time
    elif position < schedule.green_seconds + schedule.yellow_seconds:
        signal_color = "yellow"
        next_crossing_time = arrival.arrival_time + cycle_seconds - position
    else:
        signal_color = "red"
        next_crossing_time = arrival.arrival_time + cycle_seconds - position

    wait_seconds = next_crossing_time - arrival.arrival_time
    return ArrivalEvaluation(
        arrival_id=arrival.arrival_id,
        intersection_id=arrival.intersection_id,
        arrival_time=arrival.arrival_time,
        signal_color=signal_color,
        may_cross=signal_color == "green",
        next_crossing_time=next_crossing_time,
        wait_seconds=wait_seconds,
    )


