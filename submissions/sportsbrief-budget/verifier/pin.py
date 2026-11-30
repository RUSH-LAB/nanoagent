"""pin_packing, the pack-briefing reference: its budget is in range and its answer key follows the rules."""

from . import rules
from .checks import plain, result


def budget_problem(budget):
    if not rules.MIN_BUDGET <= budget <= rules.MAX_BUDGET:
        return f"budget_tokens must be {rules.MIN_BUDGET} to {rules.MAX_BUDGET}, not {budget}"
    return None


def key_problem(pin):
    """What is wrong with the plain answer key ``pin``, or None: its snippets are the bundled briefing
    and its best selection is what the rules give within its budget."""
    problem = budget_problem(pin["budget_tokens"])
    if problem:
        return f"the pinned task is not valid: {problem}"
    problem = rules.stamp_problem(pin["pinned_at"])
    if problem:
        return f"the pinned time is not a UTC time: {problem}"
    problem = rules.briefing_problem(pin["briefing"], pin["snippets"])
    if problem:
        return f"the pinned snippets are not the bundled {pin['briefing']}: {problem}"
    if pin["briefing_sha256"] != rules.sha256(pin["snippets"]):
        return "the pinned snippets do not match their own sha256"
    if (pin["best_importance"], pin["best_tokens"], pin["best_selection"]) != rules.best(pin["snippets"], pin["budget_tokens"]):
        return "the pinned best selection is not what the rules give on the pinned snippets within the budget"
    return None


def verify_input(value):
    problem = budget_problem(value.budget_tokens)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    given, pin = plain(input_value), plain(output_value)
    for name in ("briefing", "budget_tokens"):
        if pin[name] != given[name]:
            return result(False, f"the answer key's {name} is {pin[name]!r}, not the task's {given[name]!r}")
    problem = key_problem(pin)
    if problem:
        return result(False, problem)
    return result(True, "the answer key follows the rules", best_importance=pin["best_importance"], best_tokens=pin["best_tokens"])
