"""The plan-semesters task: the catalog's blocker, or a valid plan no longer than the greedy plan.

The fewest semesters under a credit cap is hard to find in general, so the bound is the greedy plan's
length, which the verifier builds itself: any valid plan at least as short passes.
"""

from .checks import blocked, cap_problem, catalog_problem, first_problem, greedy_plan, report, result


def verify_task(arguments, output, reference, workspace):
    problem = first_problem(catalog_problem(arguments.courses), cap_problem(arguments.max_credits))
    if problem:
        return result(False, f"the request is not valid: {problem}")
    blocker, blamed = blocked(arguments.courses, arguments.max_credits)
    if blocker is not None:
        if output.blocker is not blocker:
            return result(False, f"no plan exists: the blocker is {blocker.value}", blamed=blamed)
        if output.semesters:
            return result(False, "no plan exists, so semesters must be empty")
        return result(True, f"no plan exists ({blocker.value}), and the output says so", blamed=blamed)
    if output.blocker is not None:
        return result(False, f"a plan exists, so there is no blocker, not {output.blocker.value}")
    _, problems = report(arguments.courses, arguments.max_credits, output.semesters)
    found = {name: codes for name, codes in problems.items() if codes}
    if found:
        name = next(iter(found))
        return result(False, f"the plan is not valid: {name} {found[name]}", problems=found)
    bound = len(greedy_plan(arguments.courses, arguments.max_credits))
    if len(output.semesters) > bound:
        return result(False, f"the plan takes {len(output.semesters)} semesters, but {bound} are enough", bound=bound)
    return result(True, f"a valid plan in {len(output.semesters)} semesters (greedy: {bound})", semesters=bound)
