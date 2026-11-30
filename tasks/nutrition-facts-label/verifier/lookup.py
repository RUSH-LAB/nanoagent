"""get_ingredient (and the look-up-ingredient task): one ingredient exactly as the bundled table lists it."""

import dataclasses

from .checks import result, written
from .data import NUTRIENTS, PORTIONS, ingredients


def verify_input(value):
    if value.id not in ingredients():
        return result(False, f"unknown ingredient id {value.id!r}: list_ingredients gives every id")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    item = ingredients().get(input_value.id)
    if item is None or output_value.id != input_value.id:
        return result(False, f"the output is not ingredient {input_value.id!r}")
    if (output_value.name, output_value.piece, output_value.note) != (item["name"], item["piece"], item["note"]):
        return result(False, f"{input_value.id}'s name, piece or note is not the bundled table's")
    given = dataclasses.asdict(output_value.per_100g)
    wrong = [key for key in NUTRIENTS if written(given[key]) != item["per_100g"][key]]
    if wrong:
        return result(
            False, f"{input_value.id}'s {', '.join(wrong)} per 100 g differ from the bundled table", wrong=wrong
        )
    portions = [(portion.unit.value, written(portion.grams)) for portion in output_value.portions]
    if portions != [(unit, item["portions"][unit]) for unit in PORTIONS if unit in item["portions"]]:
        return result(False, f"{input_value.id}'s portions are not the bundled table's, in cup, tbsp, tsp, piece order")
    return result(True, f"{input_value.id} is as the bundled table lists it")


def verify_task(arguments, output, reference, workspace):
    """The look-up-ingredient task's verdict: its output judged as get_ingredient's."""
    problem = verify_input(arguments)
    return problem if not problem["valid"] else verify_output(arguments, output, workspace)
