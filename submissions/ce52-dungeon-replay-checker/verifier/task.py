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
    receipt, problem = read_json(Path(workspace) / "replays" / (report["run"] + ".read.json"))
    if problem or receipt != {"run": report["run"], "task": task, "grid": pin["grid"]}:
        return result(False, problem or "level receipt differs from pinned originals")
    answer = expected(task, pin["grid"])
    wrong = [{"field": k, "expected": v, "actual": report[k]} for k, v in answer.items() if report[k] != v]
    if wrong:
        return result(False, "saved replay differs from the required final state", mismatches=wrong)
    return result(
        True,
        "Saved replay has the exact position, inventory, grid and invalid actions",
        actions=len(task["actions"]),
        invalid=len(answer["invalid_actions"]),
        escaped=answer["escaped"],
    )
