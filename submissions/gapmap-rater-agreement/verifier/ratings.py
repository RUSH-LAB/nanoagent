"""get_ratings: a known dataset in; out, its table: at least 2 unique labels, raters unique and sorted, and at
least one gap, with ids unique and sorted, each rated by known raters with known labels."""

from .checks import dataset_problem, plain_gaps, result
from .rules import ratings_problem


def verify_input(value):
    problem = dataset_problem(value.dataset)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    gaps = plain_gaps(output_value.gaps)
    if not gaps:
        return result(False, "a table has at least one gap")
    problem = ratings_problem(list(output_value.labels), list(output_value.raters), gaps)
    if problem:
        return result(False, problem)
    ratings = sum(len(gap["ratings"]) for gap in gaps)
    return result(True, "the ratings are well formed", labels=len(output_value.labels), raters=len(output_value.raters), gaps=len(gaps), ratings=ratings)
