from contract import PlanKind, Task, Tool

from .presets import KITCHENS, MENUS, constraints
from .schedule import grade_schedule, optimal_start


def result(valid, message, **details):
    return {"valid": valid, "score": int(valid), "message": message, "details": details}


def verify_input(tool, value):
    Tool(tool)
    if value.menu_id not in dict(MENUS):
        return result(False, f"Unknown menu {value.menu_id}.")
    if value.kitchen_id not in dict(KITCHENS):
        return result(False, f"Unknown kitchen {value.kitchen_id}.")
    if not 0 <= value.serving_minute < 1440:
        return result(False, "Serving minute must be between 0 and 1439.")
    return result(True, "Input is valid.")


def verify_output(tool, input_value, output_value, workspace):
    checked = verify_input(tool, input_value)
    if not checked["valid"]:
        return checked
    matches = output_value == constraints(input_value)
    return result(matches, "Preset verified." if matches else "Tool output differs from the pinned preset.")


def verify_task(task, arguments, output, reference, workspace):
    Task(task)
    checked = verify_input(Tool.INSPECT, arguments)
    if not checked["valid"]:
        return checked
    fixture = constraints(arguments)
    if output.plan.kind is PlanKind.INFEASIBLE:
        if output.plan.steps is not None:
            return result(False, "An infeasibility claim must have null steps.")
        optimal = optimal_start(fixture)
        if optimal is None:
            return result(True, "No schedule fits the planning window.", serving_minute=fixture.serving_minute)
        return result(
            False,
            f"A feasible schedule starts at minute {optimal}.",
            optimal_start=optimal,
            serving_minute=fixture.serving_minute,
        )
    if output.plan.steps is None:
        return result(False, "A schedule must include its steps.")
    try:
        details = grade_schedule(fixture, output.plan.steps)
    except ValueError as error:
        return result(False, str(error), serving_minute=fixture.serving_minute)
    optimal = optimal_start(fixture)
    submitted = details["submitted_start"]
    if optimal is None or optimal < submitted:
        raise RuntimeError("Exact search disagrees with the feasible submission.")
    lost = optimal - submitted
    message = (
        "Latest possible start."
        if not lost
        else (f"Submitted start is minute {submitted}. Optimal start is minute {optimal}, {lost} minutes later.")
    )
    return result(lost == 0, message, optimal_start=optimal, minutes_lost=lost, **details)
