"""start_episode: the start page and the already-tried memory."""

from .checks import START, ids_problem, result, seed_problem


def verify_input(value):
    problem = seed_problem(value.seed)
    return result(problem is None, problem or "input is valid")


def verify_output(input_value, output_value, workspace):
    if output_value.seed != input_value.seed:
        return result(False, "the episode is for another seed")
    if output_value.start_page_id != START or not output_value.target_title.strip():
        return result(False, f"an episode starts on {START} and names its target's title")
    keys = [(found.page_id, found.action_id) for found in output_value.tried]
    if len(set(keys)) != len(keys):
        return result(False, "the memory lists an action twice")
    for page, act in keys:
        problem = ids_problem(page, act)
        if problem:
            return result(False, f"the memory holds a malformed action: {problem}")
    return result(True, "episode is well formed", tried=len(keys))
