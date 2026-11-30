"""load_week: the shop-week answer key."""

from .checks import key_problem, result, week_input
from .rules import judge
from .task import expected_entries, given_entries

verify_input = week_input


def verify_output(input_value, output_value, workspace):
    if output_value.week != input_value.week:
        return result(False, f"the answer key is for {output_value.week!r}, not {input_value.week!r}")
    problem = key_problem(output_value)
    if problem:
        return result(False, problem)
    if given_entries(output_value.items, output_value.flags) != expected_entries(judge(output_value)):
        return result(False, "the answer key's list or flags differ from the rules' recomputation")
    return result(True, "the answer key follows the rules", items=len(output_value.items), flags=len(output_value.flags))
