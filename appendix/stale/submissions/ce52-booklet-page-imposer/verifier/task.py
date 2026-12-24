from pathlib import Path

from .checks import FIELDS, expected_read, expected_sheets, pin_problem, plain, read_json, result, saved_problem


def verify_task(arguments, output, reference, workspace):
    task, report, pin = plain(arguments), plain(output), plain(reference)
    problem = pin_problem(task, pin) or saved_problem(report, workspace)
    if problem:
        return result(False, problem)
    if report["task"] != task:
        return result(False, "submitted document differs")
    if report["run"] in pin["prior_runs"]:
        return result(False, "artifact belongs to a prior run")
    receipt, problem = read_json(Path(workspace) / "booklets" / (report["run"] + ".read.json"))
    if problem:
        return result(False, problem)
    if receipt != expected_read(task, report["run"]):
        return result(False, "layout receipt differs from the pinned document")
    expected = expected_sheets(task)
    actual = report["sheets"]
    if len(expected) != len(actual):
        return result(False, "sheet count differs", expected=len(expected), actual=len(actual))
    mismatches = []
    for want, got in zip(expected, actual):
        for field in ("sheet", *FIELDS):
            if want[field] != got[field]:
                mismatches.append(
                    {"sheet": want["sheet"], "slot": field, "expected": want[field], "actual": got[field]}
                )
    if mismatches:
        return result(False, "page placement or sheet order differs", mismatches=mismatches)
    return result(
        True,
        "Saved and submitted booklet assign every page and blank correctly",
        pages=len(task["pages"]),
        sheets=len(expected),
        blanks=len(expected) * 4 - len(task["pages"]),
    )
