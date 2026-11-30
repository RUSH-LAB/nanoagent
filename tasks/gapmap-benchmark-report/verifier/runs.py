"""get_runs: a known dataset in; out, its log: at least one run, ids unique and sorted, a known method and
status, and positive int measurements."""

from .checks import dataset_problem, plain_runs, result
from .rules import runs_problem


def verify_input(value):
    problem = dataset_problem(value.dataset)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    runs = plain_runs(output_value.runs)
    if not runs:
        return result(False, "a log has at least one run")
    problem = runs_problem(runs)
    if problem:
        return result(False, problem)
    sizes = len({run["corpus_size"] for run in runs})
    failed = sum(run["status"] == "failed" for run in runs)
    return result(True, "the runs are well formed", runs=len(runs), sizes=sizes, failed=failed)
