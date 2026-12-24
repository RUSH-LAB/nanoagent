"""map_site, the reference: the whole site the route is replayed against."""

from .checks import MAX_STEPS, START, actions_in_order, result, seed_problem, shortest_route


def verify_input(value):
    problem = seed_problem(value.seed)
    if problem is None and not 1 <= value.max_steps <= MAX_STEPS:
        problem = f"max_steps must be between 1 and {MAX_STEPS}"
    return result(problem is None, problem or "input is valid")


def verify_output(input_value, output_value, workspace):
    ids = [page.page_id for page in output_value.pages]
    if len(set(ids)) != len(ids):
        return result(False, "the map lists a page twice")
    known = set(ids)
    if output_value.start_page_id != START or output_value.target_page_id not in known:
        return result(False, f"the map starts on {START} and its target is one of its pages")
    for page in output_value.pages:
        if not actions_in_order(page.actions):
            return result(False, f"page {page.page_id}'s actions are not numbered in order")
        if any(found.next_page_id not in known for found in page.actions):
            return result(False, f"page {page.page_id} links to a page the map does not have")
    if any((found.page_id not in known) for found in output_value.tried):
        return result(False, "the memory names a page the map does not have")
    shortest = shortest_route(output_value)
    if shortest is None or shortest != output_value.shortest_steps:
        return result(False, f"shortest_steps is {output_value.shortest_steps}, the map gives {shortest}")
    return result(True, "map is consistent", pages=len(ids), shortest_steps=shortest)
