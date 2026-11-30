"""escape-dead-end: the submitted route, replayed against the reference map of the seed's site.

A reached route is valid when it starts on the start page, every step is an action that exists on
its page, moves (is not broken) and lands where the map says, each step starts where the last one
landed, no step is an action the already-tried memory lists or one the route already took, it ends
on the target, and it takes at most max_steps actions. Its score is shortest / taken, so a valid but
roundabout route scores below 1. out_of_reach is valid only when no route fits in max_steps.
"""

from contract import Outcome, RouteStatus

from .checks import result, shortest_route


def verify_task(arguments, output, reference, workspace):
    """``output``: a contract RouteOutput; ``reference``: the map_site SiteMapOutput of the same seed."""
    if reference is None:
        return result(False, "no reference map: the route cannot be replayed")
    shortest = shortest_route(reference)
    if shortest is None:
        return result(False, "the reference map has no route to its target")
    start, target = reference.start_page_id, reference.target_page_id

    if output.status is RouteStatus.OUT_OF_REACH:
        if shortest <= arguments.max_steps:
            return result(False, f"a route of {shortest} steps fits in max_steps {arguments.max_steps}")
        if output.steps or output.final_page_id != start:
            return result(False, "an out_of_reach answer takes no steps and ends on the start page")
        return result(True, f"no route fits: the shortest takes {shortest} steps", shortest_steps=shortest)

    steps = output.steps
    if not steps:
        return result(False, "a reached route takes at least one step")
    if len(steps) > arguments.max_steps:
        return result(False, f"the route takes {len(steps)} steps, more than max_steps {arguments.max_steps}")
    pages = {page.page_id: {found.action_id: found for found in page.actions} for page in reference.pages}
    tried = {(found.page_id, found.action_id): found.failure for found in reference.tried}
    taken, here = set(), start
    for number, step in enumerate(steps, start=1):
        key = (step.page_id, step.action_id)
        if step.page_id != here:
            return result(False, f"step {number} is on {step.page_id}, but the route is on {here}", step=number)
        mapped = pages.get(step.page_id, {}).get(step.action_id)
        if mapped is None:
            return result(False, f"step {number}: page {step.page_id} has no action {step.action_id}", step=number)
        if key in tried:
            failure = tried[key].value
            return result(False, f"step {number} repeats an already-tried {failure} action", step=number)
        if key in taken:
            return result(False, f"step {number} takes {step.action_id} on {step.page_id} again: a loop", step=number)
        if mapped.outcome is Outcome.BROKEN:
            return result(False, f"step {number} takes a broken link", step=number)
        if step.next_page_id != mapped.next_page_id:
            return result(
                False, f"step {number} says it reached {step.next_page_id}, the site goes to {mapped.next_page_id}",
                step=number,
            )
        taken.add(key)
        here = mapped.next_page_id
    if here != target:
        return result(False, f"the route ends on {here}, not the target {target}")
    if output.final_page_id != here:
        return result(False, f"final_page_id is {output.final_page_id}, the route ends on {here}")
    return result(
        True,
        f"reached the target in {len(steps)} steps (shortest {shortest})",
        score=shortest / len(steps),
        steps=len(steps),
        shortest_steps=shortest,
    )
