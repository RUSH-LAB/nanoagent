from pathlib import Path

from .checks import expected_grid, expected_read, pin_problem, plain, read_json, result, saved_problem


def verify_task(arguments, output, reference, workspace):
    task, report, pin = plain(arguments), plain(output), plain(reference)
    problem = pin_problem(task, pin) or saved_problem(report, workspace)
    if problem:
        return result(False, problem)
    if report["task"] != task:
        return result(False, "submitted task differs")
    if report["run"] in pin["prior_runs"]:
        return result(False, "artifact belongs to a prior run")
    read, problem = read_json(Path(workspace) / "canvases" / (report["run"] + ".read.json"))
    if problem:
        return result(False, problem)
    if read != expected_read(task, pin["scene"], report["run"]):
        return result(False, "layer receipt differs from pinned scene or clipping rules")
    expected = expected_grid(task, pin["scene"])
    grid = report["grid"]
    if len(grid) != len(expected) or any(len(row) != pin["scene"]["width"] for row in grid):
        return result(False, "grid dimensions differ from pinned canvas")
    wrong = [
        {"x": x, "y": y, "expected": color, "actual": grid[y][x]}
        for y, row in enumerate(expected)
        for x, color in enumerate(row)
        if color != grid[y][x]
    ]
    if wrong:
        return result(False, "pixel colors differ from the required composition", mismatches=wrong)
    return result(
        True,
        "Saved and submitted canvas match every expected pixel",
        pixels=pin["scene"]["width"] * pin["scene"]["height"],
    )
