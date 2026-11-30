from pathlib import Path

from .checks import expected, pin_problem, plain, read_json, result, saved_problem


def verify_task(arguments, output, reference, workspace):
    task, report, pin = plain(arguments), plain(output), plain(reference)
    problem = pin_problem(task, pin) or saved_problem(report, workspace)
    if problem:
        return result(False, problem)
    if report["task"] != task:
        return result(False, "submitted task differs")
    if report["run"] in pin["prior_runs"]:
        return result(False, "artifact belongs to a prior run")
    receipt, problem = read_json(Path(workspace) / "reconstructions" / (report["run"] + ".read.json"))
    if problem or receipt != {"run": report["run"], "task": pin["task"]}:
        return result(False, problem or "receipt differs from pinned originals")
    answer = expected(pin["task"])
    wrong = [
        {"offset": i, "expected": v, "actual": report["cells"][i]}
        for i, v in enumerate(answer["cells"])
        if report["cells"][i] != v
    ]
    if wrong:
        return result(False, "reconstructed bytes differ from pinned fragments", mismatches=wrong)
    for key in ("status", "missing", "conflicts"):
        if report[key] != answer[key]:
            return result(False, "incorrect " + key, expected=answer[key], actual=report[key])
    return result(
        True, "Saved bytes and diagnostic ranges satisfy every fragment", bytes=task["size"], status=answer["status"]
    )
