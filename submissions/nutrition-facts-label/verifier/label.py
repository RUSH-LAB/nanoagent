"""The make-nutrition-label verdict: 20 named checks, in order.

The first eight are gates (the answer key, the echo of the task, the saved file and the rows' shape):
if any fails the score is 0. The other twelve are the label's values (serving size, calories and one
check per nutrient row), each against the panel the verifier's own rules (fda.py) declare for the
reference's exact per-serving amounts; with every gate holding, the score is the share of them right.
The verdict is valid only when all 20 hold."""

from pathlib import Path

from .checks import check, finite, plain, result, shown, summary, written
from .fda import CALORIES, DAILY_VALUES, ORDER, RULE, SERVING, rule_words, unit
from .files import differences, label_json, label_path, named, read_label
from .pin import plain_panel, reference_checks

GATES = (
    "reference",
    "reference-data",
    "reference-amounts",
    "reference-rounding",
    "echo",
    "saved-file",
    "file-matches",
    "rows-shape",
)
WAITING = "Not checked: there is no usable reference"


def declared(amount, less_than, nutrient):
    """A declaration in words: "2.5 g", "less than 1 g"."""
    return f"{'less than ' if less_than else ''}{shown(amount)} {unit(nutrient)}"


def percent_words(nutrient, amount, less_than):
    if nutrient not in DAILY_VALUES:
        return f"{nutrient} has no Daily Value, so dv is null"
    counted = 0 if less_than else amount
    return f"dv = {shown(counted)} / {DAILY_VALUES[nutrient]} x 100 = {shown(counted * 100 / DAILY_VALUES[nutrient])}, nearest 1"


def row_check(nutrient, rows, expected, amount):
    """One nutrient's row against the rules' declaration of its exact per-serving ``amount``."""
    name = f"row:{nutrient}"
    if expected is None:
        return check(name, None, message=WAITING)
    want = expected["rows"][nutrient]
    plain_want = {"amount": plain(want["amount"]), "less_than": want["less_than"], "dv": want["dv"]}
    row = next((row for row in rows if row.nutrient.value == nutrient), None)
    if row is None:
        return check(
            name, False, plain_want, None, f"there is no {nutrient} row: the label must declare all 10 nutrients"
        )
    actual = {"amount": plain(row.amount), "less_than": row.less_than, "dv": row.dv}
    given = finite(row.amount)
    if given == want["amount"] and row.less_than == want["less_than"] and row.dv == want["dv"]:
        return check(name, True, plain_want, actual)
    why = f"{shown(amount)} {unit(nutrient)} per serving is {rule_words(amount, RULE[nutrient])}"
    if given == want["amount"] and row.less_than == want["less_than"]:
        message = f"{nutrient} dv is {row.dv}, expected {want['dv']}: {percent_words(nutrient, want['amount'], want['less_than'])}"
    else:
        shown_given = declared(written(row.amount), row.less_than, nutrient) if given is not None else repr(row.amount)
        message = f"{nutrient} is declared {shown_given}, expected {declared(want['amount'], want['less_than'], nutrient)}: {why}"
        if row.dv != want["dv"]:
            message += f"; and dv {row.dv}, expected {want['dv']}"
    return check(name, False, plain_want, actual, message)


def value_checks(output, amounts, expected):
    if expected is None:
        return [
            check(name, None, message=WAITING) for name in ("serving-size", "calories", *(f"row:{n}" for n in ORDER))
        ]
    size, calories = expected["serving_size_g"], expected["calories"]
    checks = [
        check(
            "serving-size",
            output.serving_size_g == size,
            size,
            output.serving_size_g,
            f"serving_size_g is {output.serving_size_g}, expected {size}: {shown(amounts['grams'])} g per serving,"
            f" {rule_words(amounts['grams'], SERVING)}",
        ),
        check(
            "calories",
            output.calories == calories,
            calories,
            output.calories,
            f"calories is {output.calories}, expected {calories}: {shown(amounts['calories_kcal'])} kcal per serving is"
            f" {rule_words(amounts['calories_kcal'], CALORIES)}",
        ),
    ]
    return checks + [row_check(nutrient, output.rows, expected, amounts[nutrient]) for nutrient in ORDER]


def submission_checks(arguments, output, workspace):
    """The echo of the task, the saved file and its agreement with the submission, and the rows' shape."""
    wrong = [
        f"{field} is {given!r}, the task's is {wanted!r}"
        for field, given, wanted in (
            ("name", output.name, arguments.name),
            ("servings", output.servings, arguments.servings),
        )
        if given != wanted
    ]
    checks = [
        check(
            "echo",
            not wrong,
            {"name": arguments.name, "servings": arguments.servings},
            {"name": output.name, "servings": output.servings},
            f"{'; '.join(wrong)}: name and servings must be the task's, exactly as given",
        )
    ]
    expected_path = label_path(arguments.name)
    saved, problem = read_label(Path(workspace), output.path, expected_path)
    checks.append(check("saved-file", problem is None, expected_path, output.path, problem or ""))
    if saved is None:
        checks.append(check("file-matches", None, message="Not checked: saved-file did not hold"))
    else:
        changed = differences(saved, label_json(output))
        checks.append(
            check(
                "file-matches",
                not changed,
                message=f"the submission differs from {expected_path} in {named(changed)}: submit exactly what save_label returned",
            )
        )
    order = [row.nutrient.value for row in output.rows]
    checks.append(
        check(
            "rows-shape",
            order == list(ORDER),
            list(ORDER),
            order,
            f"rows must be the {len(ORDER)} nutrients once each, in order: {', '.join(ORDER)}",
        )
    )
    return checks


def verify_task(arguments, output, reference, workspace):
    checks, amounts, expected = reference_checks(arguments, reference)
    checks += submission_checks(arguments, output, workspace)
    checks += value_checks(output, amounts, expected)
    gates = [entry for entry in checks if entry["id"] in GATES]
    values = [entry for entry in checks if entry["id"] not in GATES]
    right = sum(entry["ok"] is True for entry in values)
    score = right / len(values) if all(entry["ok"] is True for entry in gates) else 0.0
    details = {"checks": checks, "expected": None if expected is None else plain_panel(expected)}
    if all(entry["ok"] is True for entry in checks):
        message = (
            f"All {len(checks)} checks hold: {output.name}, {output.servings} serving{'s' if output.servings != 1 else ''}"
            f" of {output.serving_size_g} g,"
            f" {output.calories} calories, every row as the FDA rules declare it"
        )
        return result(True, message, score=1.0, **details)
    return result(False, summary(checks), score=score, **details)
