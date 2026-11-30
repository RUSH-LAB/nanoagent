"""The screen_cities tool's checks and the find-cities task's: the cities are Open-Meteo's, as the reference screened them."""

import math

from contract import Comparison

from .checks import date_problem, names_problem, result


def verify_input(value):
    problem = date_problem(value)
    if not problem and not math.isfinite(value.threshold):
        problem = "threshold must be a number"
    return result(False, problem) if problem else result(True, "input is valid")


def screen_problem(input_value, output_value):
    """What is wrong with a contract ScreenOutput for the contract ScreenInput ``input_value``, or None."""
    asked = (input_value.date, input_value.measure, input_value.comparison, input_value.threshold)
    if (output_value.date, output_value.measure, output_value.comparison, output_value.threshold) != asked:
        return "date, measure, comparison or threshold is not the one asked for"
    problem = names_problem(output_value.cities)
    if problem:
        return problem
    at_least = output_value.comparison == Comparison.AT_LEAST
    for city in output_value.cities:
        if city.value < output_value.threshold if at_least else city.value > output_value.threshold:
            return f"{city.city}'s {city.value} does not meet the threshold {output_value.threshold}"
    order = [(-city.value if at_least else city.value, city.city) for city in output_value.cities]
    if order != sorted(order):
        return "cities are not most extreme first, ties by city"
    return None


def verify_output(input_value, output_value, workspace):
    problem = screen_problem(input_value, output_value)
    if problem:
        return result(False, problem)
    return result(True, f"{len(output_value.cities)} cities meet the threshold")


def verify_task(arguments, output, reference, workspace):
    """``output``: the agent's contract ScreenOutput; ``reference``: screen_cities' for the same input."""
    problem = screen_problem(arguments, output)
    if problem:
        return result(False, problem)
    if output.cities == reference.cities:
        return result(True, f"the {len(output.cities)} cities are Open-Meteo's", cities=[c.city for c in output.cities])
    found = {city.city: city for city in output.cities}
    expected = {city.city: city for city in reference.cities}
    agreed = found.keys() & expected.keys()
    return result(
        False,
        "the cities are not the ones Open-Meteo's weather gives",
        score=sum(found[name] == expected[name] for name in agreed) / len(found.keys() | expected.keys()),
        missing=sorted(expected.keys() - found.keys()),
        extra=sorted(found.keys() - expected.keys()),
        differing=sorted(name for name in agreed if found[name] != expected[name]),
    )
