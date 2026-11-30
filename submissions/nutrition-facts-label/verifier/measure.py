"""measure_recipe: each line's grams and the recipe's totals, as the verifier's own exact sums round to 6 decimals."""

import dataclasses

from .checks import result
from .data import NUTRIENTS, line_weights, lines_problem, recipe_totals, returned


def verify_input(value):
    problem = lines_problem(value.ingredients)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    lines = input_value.ingredients
    if [line.ingredient for line in output_value.lines] != [line.ingredient for line in lines]:
        return result(False, "the measured lines are not the given lines, in order")
    for number, (line, grams) in enumerate(zip(output_value.lines, line_weights(lines)), 1):
        if line.grams != returned(grams):
            return result(False, f"line {number}'s grams are {line.grams!r}, expected {returned(grams)!r}")
    totals = recipe_totals(lines)
    given = {"grams": output_value.total_grams, **dataclasses.asdict(output_value.totals)}
    wrong = [key for key in ("grams", *NUTRIENTS) if given[key] != returned(totals[key])]
    if wrong:
        return result(
            False, f"the recipe's {', '.join(wrong)} differ from the exact totals rounded to 6 decimals", wrong=wrong
        )
    return result(True, f"{len(lines)} lines measured")
