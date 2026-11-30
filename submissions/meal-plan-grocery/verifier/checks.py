"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import re

from .rules import DECIMAL, UNIT_OF, WHOLE, exact, normal

WEEK_NAME = re.compile(r"[a-z0-9-]+\.json")
MAX_NAMES = 20  # recipes or units one call may ask for
MAX_CONVERSIONS = 50
MOST = 6  # list entries a constraint's expected or actual shows


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def constraint(identifier, text, ok, expected=None, actual=None, message=""):
    """One constraint's entry, always with the same keys: ok is True (holds), False (fails) or None (not
    checked: a check it needs did not hold); message says why it fails or was not checked, "" when it holds."""

    def cut(value):
        if isinstance(value, list) and len(value) > MOST:
            return value[:MOST] + [f"... {len(value) - MOST} more"]
        return value

    return {
        "id": identifier,
        "constraint": text,
        "ok": ok,
        "expected": cut(expected),
        "actual": cut(actual),
        "message": "" if ok is True else message or text,
    }


def summary(constraints):
    """A failed verdict's message: the first failing constraint, its id and why, then how many more fail."""
    failed = [entry for entry in constraints if entry["ok"] is False]
    more = f" (+{len(failed) - 1} more)" if len(failed) > 1 else ""
    return f"{failed[0]['id']}: {failed[0]['message']}{more}"


def positive(text):
    return DECIMAL.fullmatch(text) is not None and exact(text) > 0


def week_input(value):
    if not WEEK_NAME.fullmatch(value.week):
        return result(False, f"{value.week!r} is not a week file name (lowercase letters, digits and '-', then .json)")
    return result(True, "input is valid")


def names_input(names, what):
    if not 1 <= len(names) <= MAX_NAMES:
        return result(False, f"give 1 to {MAX_NAMES} {what}, not {len(names)}")
    return result(True, "input is valid")


def units_problem(rows):
    """What is wrong with unit-table rows, or None: canonical positive factors, and ml, g and count each in their
    own family with factor 1 wherever they appear."""
    for row in rows:
        if not positive(row.factor):
            return f"unit {row.unit!r} has the factor {row.factor!r}: a positive canonical decimal is needed"
        for family, unit in UNIT_OF.items():
            if row.unit == unit.value and (row.family, row.factor) != (family, "1"):
                return f"{row.unit} is the {family.value} standard: its family is {family.value} and its factor 1"
    return None


def recipe_problem(recipe):
    if not (WHOLE.fullmatch(recipe.serves) and int(recipe.serves) >= 1):
        return f"recipe {recipe.name!r} serves {recipe.serves!r}: a whole number of at least 1 is needed"
    for line in recipe.lines:
        if not positive(line.amount):
            return f"recipe {recipe.name!r} has {line.ingredient!r} at {line.amount!r}: a positive canonical decimal"
    return None


def week_problem(meals, pantry):
    for meal in meals:
        if not WHOLE.fullmatch(meal.servings):
            return f"{meal.recipe!r} is planned for {meal.servings!r} servings: a whole number is needed"
    for entry in pantry:
        if not positive(entry.amount):
            return f"the pantry holds {entry.ingredient!r} at {entry.amount!r}: a positive canonical decimal"
    return None


def entries_problem(items, flags):
    """What is wrong with a shopping list and its flags as written, or None (not whether they are right)."""
    seen = set()
    for entry in [*items, *flags]:
        if entry.ingredient != normal(entry.ingredient) or not entry.ingredient:
            return f"{entry.ingredient!r} is not written lowercased and trimmed"
        if entry.ingredient in seen:
            return f"{entry.ingredient} appears more than once across the items and flags: give each ingredient once"
        seen.add(entry.ingredient)
    for item in items:
        if not (WHOLE.fullmatch(item.amount) and int(item.amount) >= 1):
            return f"{item.ingredient} has the amount {item.amount!r}: a whole number of at least 1, such as '33'"
    for flag in flags:
        if not flag.needed:
            return f"{flag.ingredient} is flagged with nothing needed"
        for side, amounts in (("needed", flag.needed), ("pantry", flag.pantry)):
            if len({amount.unit for amount in amounts}) != len(amounts):
                return f"{flag.ingredient}'s {side} names a unit more than once"
            for amount in amounts:
                if not (WHOLE.fullmatch(amount.amount) and int(amount.amount) >= 1):
                    return f"{flag.ingredient}'s {side} has the amount {amount.amount!r}: a whole number of at least 1"
    return None


def key_problem(key):
    """What is wrong with the answer key's data, or None (not yet whether its list follows the rules)."""
    if not WEEK_NAME.fullmatch(key.week):
        return f"{key.week!r} is not a week file name"
    units = [row.unit for row in key.units]
    if len(set(units)) != len(units):
        return "the unit table lists a unit twice"
    problem = units_problem(key.units)
    if problem:
        return problem
    standards = {row.unit: row.family for row in key.units}
    if any(standards.get(unit.value) is not family for family, unit in UNIT_OF.items()):
        return "the unit table lacks a standard unit (ml, g or count)"
    names = [recipe.name for recipe in key.recipes]
    if len(set(names)) != len(names):
        return "the answer key lists a recipe twice"
    for recipe in key.recipes:
        problem = recipe_problem(recipe)
        unknown = [line.unit for line in recipe.lines if line.unit not in standards]
        if problem or unknown:
            return problem or f"recipe {recipe.name!r} uses the unknown unit {unknown[0]!r}"
    unplanned = [meal.recipe for meal in key.meals if meal.recipe not in names]
    if unplanned:
        return f"the week plans {unplanned[0]!r}, which the answer key has no recipe for"
    unknown = [entry.unit for entry in key.pantry if entry.unit not in standards]
    if unknown:
        return f"the pantry uses the unknown unit {unknown[0]!r}"
    return week_problem(key.meals, key.pantry) or entries_problem(key.items, key.flags)

