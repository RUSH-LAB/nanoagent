from pathlib import Path

from .checks import plain, read_json, result, task_problem, token_ok


def verify_input(value):
    problem = task_problem(plain(value))
    return result(not problem, problem or "valid reconstruction task")


def verify_output(input_value, output_value, workspace):
    task, read = plain(input_value), plain(output_value)
    problem = task_problem(task)
    if problem:
        return result(False, problem)
    if not isinstance(read, dict) or set(read) != {"run", "task"} or not token_ok(read["run"]) or read["task"] != task:
        return result(False, "malformed read or different task")
    saved, problem = read_json(Path(workspace) / "reconstructions" / (read["run"] + ".read.json"))
    return result(not problem and saved == read, problem or "original fragments match the receipt")
