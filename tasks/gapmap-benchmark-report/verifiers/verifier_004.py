"""Use case 004 of gapmap-benchmark-report: the per-size summary of its results.csv, counting a method at a size
only with at least 2 ok runs."""

from bench import answer, check_answer

MIN_RUNS = 2  # the fewest ok runs per method the prompt asks for
EXPECTED = answer("004", MIN_RUNS)


def check(run):
    return check_answer(run, EXPECTED)
