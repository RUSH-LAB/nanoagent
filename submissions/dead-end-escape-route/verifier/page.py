"""open_page: a page's title and its actions."""

from .checks import actions_in_order, ids_problem, result, seed_problem


def verify_input(value):
    problem = seed_problem(value.seed) or ids_problem(value.page_id)
    return result(problem is None, problem or "input is valid")


def verify_output(input_value, output_value, workspace):
    if output_value.page_id != input_value.page_id:
        return result(False, f"asked for page {input_value.page_id}, got {output_value.page_id}")
    if not output_value.title.strip() or not output_value.actions:
        return result(False, "a page has a title and at least one action")
    if not actions_in_order(output_value.actions):
        return result(False, "a page's actions are numbered a0, a1, ... in order")
    if any(not found.label.strip() for found in output_value.actions):
        return result(False, "every action has a label")
    return result(True, "page is well formed", actions=len(output_value.actions))
