"""save_label: the label's shape on the way in, and the file it wrote on the way out."""

from pathlib import Path

from .checks import finite, result
from .data import name_problem
from .fda import DAILY_VALUES, ORDER
from .files import differences, label_json, label_path, named, read_label

# The only "less than" declarations: cholesterol "less than 5 mg", the gram nutrients "less than 1 g".
LESS_THAN = {
    "cholesterol_mg": 5,
    "total_carbohydrate_g": 1,
    "dietary_fiber_g": 1,
    "total_sugars_g": 1,
    "added_sugars_g": 1,
    "protein_g": 1,
}


def label_problem(value):
    """What keeps a contract SaveLabelInput from being a well-formed label, or None. Its values are not judged."""
    problem = name_problem(value.name, value.servings)
    if problem:
        return problem
    if value.serving_size_g < 0 or value.calories < 0:
        return "serving_size_g and calories must not be negative"
    if tuple(row.nutrient.value for row in value.rows) != ORDER:
        return f"rows must be the {len(ORDER)} nutrients once each, in order: {', '.join(ORDER)}"
    for row in value.rows:
        nutrient = row.nutrient.value
        amount = finite(row.amount)
        if amount is None or amount < 0:
            return f"{nutrient}: the amount must be a number 0 or above, not {row.amount!r}"
        if row.less_than and amount != LESS_THAN.get(nutrient):
            allowed = f"amount {LESS_THAN[nutrient]}" if nutrient in LESS_THAN else "no less_than declaration"
            return f"{nutrient}: less_than is true, but {nutrient} allows {allowed}"
        if nutrient in DAILY_VALUES and (row.dv is None or row.dv < 0):
            return f"{nutrient}: dv must be a whole percent, 0 or above"
        if nutrient not in DAILY_VALUES and row.dv is not None:
            return f"{nutrient}: dv must be null, {nutrient} has no Daily Value"
    return None


def verify_input(value):
    problem = label_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    expected = label_path(input_value.name)
    given = label_json(input_value)
    if label_json(output_value) != given:
        return result(False, "the returned label is not the label given")
    saved, problem = read_label(Path(workspace), output_value.path, expected)
    if problem:
        return result(False, problem)
    changed = differences(saved, given)
    if changed:
        return result(False, f"{expected} differs from the label given in {named(changed)}")
    return result(True, f"the label is saved at {expected}")
