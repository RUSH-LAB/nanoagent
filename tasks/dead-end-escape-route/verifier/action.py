"""take_action: what each of up to 20 actions does, and the page it leads to."""

from contract import Outcome

from .checks import MAX_ACTIONS, actions_in_order, ids_problem, result, seed_problem


def verify_input(value):
    problem = seed_problem(value.seed)
    keys = [(ref.page_id, ref.action_id) for ref in value.actions]
    if problem is None and not 1 <= len(keys) <= MAX_ACTIONS:
        problem = f"give 1 to {MAX_ACTIONS} actions"
    if problem is None and len(set(keys)) != len(keys):
        problem = "an action is given twice"
    for page, act in keys:
        problem = problem or ids_problem(page, act)
    return result(problem is None, problem or "input is valid")


def verify_output(input_value, output_value, workspace):
    asked = [(ref.page_id, ref.action_id) for ref in input_value.actions]
    if [(found.page_id, found.action_id) for found in output_value.results] != asked:
        return result(False, "the results are not for the actions given, in order")
    for found in output_value.results:
        where = f"{found.action_id} on {found.page_id}"
        problem = ids_problem(found.next_page_id)
        if problem:
            return result(False, f"{where}: {problem}")
        stays = found.next_page_id == found.page_id
        if found.outcome is Outcome.BROKEN and not stays:
            return result(False, f"{where}: a broken action leaves the agent on its page")
        if found.outcome is Outcome.MOVED and stays:
            return result(False, f"{where}: a moved action leads to another page")
        if not found.next_title.strip() or not found.next_actions or not actions_in_order(found.next_actions):
            return result(False, f"{where}: the page it leads to has a title and its actions in order")
    return result(True, f"{len(output_value.results)} actions taken")
