"""draw_chart: the chart it returns is the one it saved, and shows no value."""

from pathlib import Path

from .checks import result, seed_problem

# What would give a bar's value away other than its geometry.
LEAKS = ("<title", "<desc", "data-", "<metadata")


def verify_input(value):
    problem = seed_problem(value.seed)
    if problem:
        return result(False, problem)
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    path = Path(workspace) / output_value.path
    if not path.is_file() or path.read_text(encoding="utf-8") != output_value.svg:
        return result(False, "the returned SVG is not the chart saved in the workspace", path=output_value.path)
    if not output_value.svg.startswith("<svg") or not output_value.svg.rstrip().endswith("</svg>"):
        return result(False, "the chart is not one SVG document")
    leaks = [leak for leak in LEAKS if leak in output_value.svg]
    if leaks:
        return result(False, "the chart holds text beyond its axes and labels", leaks=leaks)
    if not output_value.question.strip().endswith("?"):
        return result(False, "the question is not a question", question=output_value.question)
    return result(True, "the chart is drawn", path=output_value.path)
