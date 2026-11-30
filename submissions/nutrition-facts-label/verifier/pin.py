"""pin_label, the answer key: the task input it may be pinned for, and four checks of what it pinned,
which the make-nutrition-label verdict opens with. The verifier re-derives the per-serving amounts with
its own sums over the bundled table (data.py) and the declared panel with its own rules (fda.py)."""

import dataclasses
import re
from fractions import Fraction

from .checks import check, result, shown, summary, written
from .data import AMOUNTS, line_weights, lines_problem, name_problem, recipe_totals, sha256, to_places
from .fda import ORDER, declaration, panel

ERROR = "Reference error: "
# How pin_label writes an exact amount: a decimal, or p/q when the decimal does not end.
EXACT = re.compile(r"\d{1,400}(?:\.\d{1,400})?|\d{1,400}/[1-9]\d{0,400}")


def visible_problem(recipe):
    """Whether measure_recipe's 6-decimal totals, divided by servings, declare another label than the exact
    amounts do; such a recipe has no answer an agent could reach from what it is shown."""
    totals = recipe_totals(recipe.ingredients)
    exact = panel({key: value / recipe.servings for key, value in totals.items()})
    seen = panel({key: to_places(value) / recipe.servings for key, value in totals.items()})
    if exact == seen:
        return None
    return (
        "this recipe's exact amounts and measure_recipe's 6-decimal totals round to different labels:"
        " an amount sits within a millionth of a rounding boundary; change an amount slightly"
    )


def recipe_problem(recipe):
    """What keeps a contract RecipeInput from being a task, or None."""
    return name_problem(recipe.name, recipe.servings) or lines_problem(recipe.ingredients) or visible_problem(recipe)


def verify_input(value):
    problem = recipe_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def exact_text(text):
    """An exact amount written as a decimal or p/q, as a Fraction, or None when it is not one."""
    return Fraction(text) if EXACT.fullmatch(text) else None


def per_serving(reference):
    """(the reference's exact per-serving amounts as Fractions keyed by AMOUNTS, None) or (None, why not)."""
    texts = dataclasses.asdict(reference.per_serving)
    amounts = {key: exact_text(texts[key]) for key in AMOUNTS}
    for key, amount in amounts.items():
        if amount is None or amount < 0:
            return None, f"its per-serving {key}, {texts[key]!r}, is not an exact amount 0 or above"
    return amounts, None


def declared_json(serving_size_g, calories, rows):
    """A declared panel as plain JSON: {"serving_size_g", "calories", "rows": {nutrient: {amount, less_than, dv}}}."""
    return {
        "serving_size_g": serving_size_g,
        "calories": calories,
        "rows": {
            nutrient: {"amount": row["amount"], "less_than": row["less_than"], "dv": row["dv"]}
            for nutrient, row in rows.items()
        },
    }


def plain_panel(expected):
    """fda.panel's output with each amount as a JSON number."""
    rows = {
        nutrient: {**row, "amount": int(row["amount"]) if row["amount"].denominator == 1 else float(row["amount"])}
        for nutrient, row in expected["rows"].items()
    }
    return declared_json(expected["serving_size_g"], expected["calories"], rows)


def reference_rows(reference):
    rows = {}
    for row in reference.rows:
        amount = written(row.amount)
        rows.setdefault(row.nutrient.value, {"amount": amount, "less_than": row.less_than, "dv": row.dv})
    return rows


def first_disagreement(reference, expected):
    """Where the reference's declared panel first differs from the rules' panel, in words, or None."""
    if reference.serving_size_g != expected["serving_size_g"]:
        return f"it declares serving_size_g {reference.serving_size_g}, the rules give {expected['serving_size_g']}"
    if reference.calories != expected["calories"]:
        return f"it declares calories {reference.calories}, the rules give {expected['calories']}"
    if [row.nutrient.value for row in reference.rows] != list(ORDER):
        return "its rows are not the 10 nutrients in order"
    given = reference_rows(reference)
    for nutrient in ORDER:
        have, want = given[nutrient], expected["rows"][nutrient]
        if have != want:
            return (
                f"it declares {nutrient} {declaration(nutrient, have['amount'], have['less_than'], have['dv'])},"
                f" the rules give {declaration(nutrient, want['amount'], want['less_than'], want['dv'])}"
            )
    return None


def reference_checks(arguments, reference):
    """(the four reference checks, the reference's per-serving amounts or None, the panel the verifier's
    rules declare for them or None)."""
    lines = arguments.ingredients
    if reference is None:
        waiting = "Not checked: there is no reference"
        return (
            [
                check(
                    "reference",
                    False,
                    message="No reference: pin_label's answer key is missing, so the label cannot be checked",
                ),
                check("reference-data", None, message=waiting),
                check("reference-amounts", None, message=waiting),
                check("reference-rounding", None, message=waiting),
            ],
            None,
            None,
        )
    amounts, problem = per_serving(reference)
    pinned = [(line.ingredient, written(line.amount), line.unit) for line in reference.lines]
    if (reference.name, reference.servings) != (arguments.name, arguments.servings):
        problem = "it is pinned for another recipe name or servings"
    elif pinned != [(line.ingredient, written(line.amount), line.unit) for line in lines]:
        problem = "its ingredient lines are not the task's"
    checks = [check("reference", problem is None, message=f"{ERROR}{problem}")]
    if problem:
        waiting = "Not checked: reference did not hold"
        checks += [
            check(name, None, message=waiting) for name in ("reference-data", "reference-amounts", "reference-rounding")
        ]
        return checks, None, None
    checks.append(
        check(
            "reference-data",
            reference.data_sha256 == sha256(),
            expected=sha256(),
            actual=reference.data_sha256,
            message=f"{ERROR}the reference was computed from another ingredient table (sha256 {reference.data_sha256[:12]}...)",
        )
    )
    problem = lines_problem(lines) or name_problem(arguments.name, arguments.servings)
    if problem is None:
        own = {key: value / arguments.servings for key, value in recipe_totals(lines).items()}
        wrong = [key for key in AMOUNTS if own[key] != amounts[key]]
        if [exact_text(line.grams) for line in reference.lines] != line_weights(lines):
            problem = "its lines' grams differ from the verifier's own conversion"
        elif wrong:
            key = wrong[0]
            problem = (
                f"its per-serving {key} is {shown(amounts[key])}, the verifier's own sum over the bundled table"
                f" gives {shown(own[key])}" + (f" ({len(wrong) - 1} more differ)" if len(wrong) > 1 else "")
            )
    checks.append(check("reference-amounts", problem is None, message=f"{ERROR}{problem}"))
    expected = panel(amounts)
    disagreement = first_disagreement(reference, expected)
    if disagreement is None:
        checks.append(check("reference-rounding", True))
    else:
        pinned_rows = {
            row.nutrient.value: {"amount": row.amount, "less_than": row.less_than, "dv": row.dv}
            for row in reference.rows
        }
        checks.append(
            check(
                "reference-rounding",
                False,
                expected=plain_panel(expected),
                actual=declared_json(reference.serving_size_g, reference.calories, pinned_rows),
                message=f"{ERROR}{disagreement}: the verifier's rules (verifier/fda.py) disagree with the reference's",
            )
        )
    return checks, amounts, expected


def verify_output(input_value, output_value, workspace):
    checks, _, _ = reference_checks(input_value, output_value)
    if all(entry["ok"] for entry in checks):
        return result(True, "the answer key agrees with the verifier's own sums and rounding")
    return result(False, summary(checks), checks=checks)
