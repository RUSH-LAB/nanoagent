from .checks import count_file, count_range_problem, counts_of, gap_file, gap_set_problem, result


def verify_input(value):
    if value.first_year > value.last_year + 1:
        return result(False, "first_year must be at most last_year, or last_year + 1 for the empty range")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    given, out = input_value, output_value
    if (out.gap_set_id, out.first_year, out.last_year) != (given.gap_set_id, given.first_year, given.last_year):
        return result(False, "output is for another gap set or year range than the input")
    saved = gap_file(workspace, given.gap_set_id)
    if saved is None:
        return result(False, f"gap set {given.gap_set_id} is not saved in the workspace")
    if saved["dataset"] != given.dataset.value:
        return result(False, f"gap set {given.gap_set_id} is of {saved['dataset']}, not {given.dataset.value}")
    problem = gap_set_problem(saved) or count_range_problem(saved, given.first_year, given.last_year)
    if problem:
        return result(False, problem)
    expected = counts_of(saved, given.first_year, given.last_year)
    if [(c.a, c.b, c.count) for c in out.counts] != expected:
        return result(False, "the counts are not the gap set's pairs, in order, with their co-occurrence in the range")
    stored = count_file(workspace, given.gap_set_id, given.first_year, given.last_year)
    if stored is None:
        return result(False, "the counts are not saved in the workspace")
    if (stored["gap_set_id"], stored["dataset"], stored["first_year"], stored["last_year"]) != (
        given.gap_set_id, given.dataset.value, given.first_year, given.last_year
    ) or [(c["a"], c["b"], c["count"]) for c in stored["counts"]] != expected:
        return result(False, "the saved counts differ from this call's")
    return result(True, "every pair of the gap set is counted in the range", pairs=len(expected))
