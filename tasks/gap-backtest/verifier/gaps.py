from .checks import decimals_problem, gap_file, gap_set_problem, result, same_inputs
from .rule import gap_set_id, parse_decimal


def verify_input(value):
    problem = decimals_problem(threshold=value.threshold, max_jaccard=value.max_jaccard)
    if problem:
        return result(False, problem)
    if value.min_papers < 1:
        return result(False, "min_papers must be at least 1")
    if value.first_year > value.last_year:
        return result(False, "first_year must be at most last_year")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    given, out = input_value, output_value
    expected = gap_set_id(
        given.dataset.value, given.first_year, given.last_year, given.min_papers,
        parse_decimal(given.threshold), parse_decimal(given.max_jaccard),
    )
    if out.gap_set_id != expected:
        return result(False, f"gap_set_id must be {expected}, not {out.gap_set_id}")
    if (out.first_year, out.last_year) != (given.first_year, given.last_year):
        return result(False, "output is for another year range than the input")
    saved = gap_file(workspace, expected)
    if saved is None:
        return result(False, f"gap set {expected} is not saved in the workspace")
    if not same_inputs(saved, given.dataset.value, given.first_year, given.last_year, given.min_papers,
                       given.threshold, given.max_jaccard):
        return result(False, f"the saved gap set {expected} is for other inputs than this call")
    problem = gap_set_problem(saved)
    if problem:
        return result(False, problem)
    returned = [(g.a, g.b, g.intersection, g.union) for g in out.gaps]
    if returned != [(g["a"], g["b"], g["intersection"], g["union"]) for g in saved["gaps"]]:
        return result(False, "the gaps differ from the saved gap set's")
    if (out.gap_count, out.related_pairs) != (saved["gap_count"], saved["related_pairs"]):
        return result(False, "gap_count or related_pairs differ from the saved gap set's")
    return result(True, "the gaps in the range are saved and follow the rules", gaps=out.gap_count)
