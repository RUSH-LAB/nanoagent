"""answer_key, the task's reference, and the task itself: the agent's answer against the pinned key."""

import math

from contract import QuestionKind

from .checks import CATEGORY_KINDS, gap, result, seed_problem

BARS = (4, 8)  # fewest and most bars
TOLERANCE = 0.05  # a number is right within this share of the true value (ChartQA's relaxed accuracy)
LEAST_TOLERANCE = 0.5  # and always within half a unit
TARGETS = {QuestionKind.VALUE_OF: 1, QuestionKind.DIFFERENCE: 2}  # how many categories a question names


def verify_input(value):
    problem = seed_problem(value.seed)
    if problem:
        return result(False, problem)
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    problem = key_problem(input_value.question, output_value)
    if problem:
        return result(False, problem)
    return result(True, "the answer key follows from the chart", kind=output_value.kind)


def key_problem(kind, key):
    """What is wrong with ``key`` as the unambiguous answer to a ``kind`` question about its chart, or None."""
    if key.kind is not kind:
        return f"the key answers a {key.kind.value} question, not {kind.value}"
    categories, values = key.categories, key.values
    if not BARS[0] <= len(categories) <= BARS[1] or len(values) != len(categories):
        return f"the chart has {len(categories)} categories and {len(values)} values"
    if len({category.casefold() for category in categories}) != len(categories):
        return "two categories share a label"
    least = gap(key.axis_max)
    if any(not least <= value <= key.axis_max for value in values):
        return f"every value is from {least} to the axis's {key.axis_max}"
    if len(key.targets) != TARGETS.get(kind, 0) or any(target not in categories for target in key.targets):
        return "the question names the wrong categories"
    if (key.threshold is None) != (kind is not QuestionKind.COUNT_ABOVE):
        return "only a count_above question has a threshold"
    value = dict(zip(categories, values, strict=True))
    category, number = None, None
    match kind:
        case QuestionKind.VALUE_OF:
            number = value[key.targets[0]]
        case QuestionKind.LARGEST | QuestionKind.SMALLEST:
            first, second = sorted(values, reverse=kind is QuestionKind.LARGEST)[:2]
            if abs(first - second) < least:
                return "the two most extreme bars are too close to tell apart"
            category = categories[values.index(first)]
        case QuestionKind.DIFFERENCE:
            number = value[key.targets[0]] - value[key.targets[1]]
            if number < least:
                return "the first named bar is not clearly larger than the second"
        case QuestionKind.COUNT_ABOVE:
            if any(abs(each - key.threshold) < least for each in values):
                return "a bar is too close to the threshold to tell which side it is on"
            number = sum(each > key.threshold for each in values)
    if key.category != category or key.number != number:
        return f"the key's answer is not the chart's: {category if number is None else number}"
    return None


def verify_task(arguments, output, reference, workspace):
    if reference is None:
        return result(False, "there is no answer key to check against")
    kind = arguments.question
    problem = key_problem(kind, reference)
    if problem:
        return result(False, f"the answer key is unusable: {problem}")
    given = {"category": output.category, "number": output.number}
    if kind in CATEGORY_KINDS:
        if output.category is None or output.number is not None:
            return result(False, f"a {kind.value} question is answered with a category alone", given=given)
        labels = {category.casefold(): category for category in reference.categories}
        label = labels.get(output.category.strip().casefold())
        if label is None:
            return result(False, f"{output.category!r} is not a category on the chart", given=given)
        if label != reference.category:
            return result(False, f"{label} is not the {kind.value} category", given=given, expected=reference.category)
        return result(True, f"{label} is the {kind.value} category", given=given, expected=reference.category)
    if output.number is None or output.category is not None:
        return result(False, f"a {kind.value} question is answered with a number alone", given=given)
    if not math.isfinite(output.number):
        return result(False, "the answer is not a finite number", given=given)
    if kind is QuestionKind.COUNT_ABOVE:
        if not float(output.number).is_integer():
            return result(False, "a count is a whole number", given=given)
        if output.number != reference.number:
            return result(False, "the count is wrong", given=given, expected=reference.number)
        return result(True, "the count is right", given=given, expected=reference.number)
    tolerance = max(TOLERANCE * abs(reference.number), LEAST_TOLERANCE)
    error = abs(output.number - reference.number)
    details = {"given": given, "expected": reference.number, "tolerance": tolerance, "error": error}
    if error > tolerance:
        return result(False, "the number is outside the tolerance", **details)
    return result(True, "the number is within the tolerance", **details)
