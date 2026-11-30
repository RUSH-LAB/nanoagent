from .checks import decimals_problem, result
from .rule import is_gap, nested, parse_decimal


def verify_input(value):
    problem = decimals_problem(threshold=value.threshold, max_jaccard=value.max_jaccard)
    if problem:
        return result(False, problem)
    if value.min_papers < 1 or value.min_growth < 1:
        return result(False, "min_papers and min_growth must each be at least 1")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    given, out = input_value, output_value
    if (out.dataset, out.cutoff_year, out.min_papers, out.min_growth) != (
        given.dataset, given.cutoff_year, given.min_papers, given.min_growth
    ) or (parse_decimal(out.threshold), parse_decimal(out.max_jaccard)) != (
        parse_decimal(given.threshold), parse_decimal(given.max_jaccard)
    ):
        return result(False, "output is for other task inputs than the input")
    if not out.first_year <= out.cutoff_year <= out.last_year:
        return result(False, "cutoff_year must lie within the corpus's years")
    concepts = set(out.concepts)
    if len(concepts) != len(out.concepts) or len(concepts) < 2:
        return result(False, "the concepts must be at least 2 and unique")
    pairs = [(gap.a, gap.b) for gap in out.gaps]
    if pairs != sorted(set(pairs)):
        return result(False, "the gaps must be unique and sorted by a then b")
    max_jaccard = parse_decimal(given.max_jaccard)
    for gap in out.gaps:
        if gap.a not in concepts or gap.b not in concepts or not gap.a < gap.b or nested(gap.a, gap.b):
            return result(False, f"gap ({gap.a!r}, {gap.b!r}) is not two known, not nested concepts in order")
        if not 0 <= gap.intersection <= gap.union or gap.intersection + gap.union < 2 * out.min_papers:
            return result(False, f"gap ({gap.a!r}, {gap.b!r}) has sizes impossible for two frequent concepts")
        if not is_gap(gap.intersection, gap.union, max_jaccard):
            return result(False, f"gap ({gap.a!r}, {gap.b!r}) has Jaccard above max_jaccard")
    if [(c.a, c.b) for c in out.later] != pairs or any(c.count < 0 for c in out.later):
        return result(False, "later must count every gap, in the order of gaps, at least 0 times")
    if out.cutoff_year == out.last_year and any(c.count for c in out.later):
        return result(False, "with cutoff_year the last year, nothing comes after it, so every later count is 0")
    expected = [(c.a, c.b) for c in out.later if c.count >= out.min_growth]
    if [(pair.a, pair.b) for pair in out.emerged] != expected:
        return result(False, "emerged is not exactly the gaps whose later count is at least min_growth")
    return result(True, "every gap and emerged gap is listed", gaps=len(pairs), emerged=len(expected))
