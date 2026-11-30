"""Checks for the transit tools and the plan-route task. Pure functions of their arguments."""

import itertools

from .checks import result


def _names_problem(names, what):
    if any(not name.strip() for name in names):
        return f"{what} holds a blank stop name"
    if len(set(names)) != len(names):
        return f"{what} lists a stop twice"
    return None


def verify_stops_input(value):
    return result(True, "input is valid")


def verify_neighbors_input(value):
    problem = "stop must not be blank" if not value.stop.strip() else None
    return result(problem is None, problem or "input is valid")


def verify_check_input(value):
    problem = _names_problem(value.closed, "closed")
    if problem is None and not value.stops:
        problem = "the route must name at least one stop"
    return result(problem is None, problem or "input is valid")


def verify_route_input(value):
    problem = _names_problem([value.start], "start") or _names_problem([value.goal], "goal")
    problem = problem or _names_problem(value.closed, "closed")
    if problem is None and (value.start in value.closed or value.goal in value.closed):
        problem = "the start and the goal may not be closed"
    return result(problem is None, problem or "input is valid")


def verify_stops_output(input_value, output, workspace):
    problem = _names_problem(output.stops, "stops")
    if problem is None and output.stops != sorted(output.stops):
        problem = "stops must be sorted by name"
    if problem is None and len(output.stops) < 2:
        problem = "a network has at least two stops"
    return result(problem is None, problem or f"{len(output.stops)} stops")


def verify_neighbors_output(input_value, output, workspace):
    if output.stop != input_value.stop:
        return result(False, f"neighbors of {output.stop!r}, not {input_value.stop!r}")
    targets = [link.to for link in output.links]
    if input_value.stop in targets:
        return result(False, "a stop is not its own neighbor")
    problem = _names_problem(targets, "links")
    if problem is None and any(link.minutes <= 0 or not link.line.strip() for link in output.links):
        problem = "every ride takes positive minutes on a named line"
    return result(problem is None, problem or f"{len(targets)} neighbors")


def verify_check_output(input_value, output, workspace):
    if output.valid == bool(output.problem):
        return result(False, "valid must be true exactly when there is no problem")
    if not output.valid and output.minutes != 0:
        return result(False, "an invalid route has 0 minutes")
    if output.valid and (output.minutes < 0 or set(input_value.stops) & set(input_value.closed)):
        return result(False, "a route through a closed stop cannot be valid")
    return result(True, "the check is consistent")


def _rides(edges):
    rides = {}
    for edge in edges:
        rides[(edge.a, edge.b)] = edge.minutes
        rides[(edge.b, edge.a)] = edge.minutes
    return rides


def verify_shortest_output(input_value, output, workspace):
    if output.reachable != bool(output.example):
        return result(False, "reachable must be true exactly when there is an example")
    if output.reachable:
        rides = _rides(output.edges)
        steps = list(itertools.pairwise(output.example))
        if any(step not in rides for step in steps) or sum(rides[s] for s in steps) != output.minutes:
            return result(False, "the example does not take the stated minutes")
    return result(True, "the reference is consistent")


def verify_plan_route(arguments, output, reference, workspace):
    if reference is None:
        return result(False, "there is no reference route to judge against")
    if not reference.reachable:
        if output.reachable or output.stops or output.minutes:
            return result(False, "the goal cannot be reached without a closed stop, but a route was submitted")
        return result(True, "correctly reports that the goal cannot be reached")
    if not output.reachable or not output.stops:
        return result(False, "the goal can be reached, but no route was submitted", example=reference.example)
    stops = output.stops
    if stops[0] != arguments.start or stops[-1] != arguments.goal:
        return result(False, f"the route must run from {arguments.start} to {arguments.goal}")
    if len(set(stops)) != len(stops):
        return result(False, "the route visits a stop twice")
    if shut := [stop for stop in stops if stop in arguments.closed]:
        return result(False, f"the route passes through {shut[0]}, which is closed")
    rides = _rides(reference.edges)
    for step in itertools.pairwise(stops):
        if step not in rides:
            return result(False, f"there is no ride from {step[0]} to {step[1]}")
    minutes = sum(rides[step] for step in itertools.pairwise(stops))
    if minutes != output.minutes:
        return result(False, f"the route takes {minutes} minutes, not the {output.minutes} stated")
    if minutes != reference.minutes:
        return result(False, f"the route takes {minutes} minutes; the fastest takes {reference.minutes}",
                      score=reference.minutes / minutes, example=reference.example)
    return result(True, f"a fastest route: {minutes} minutes")
