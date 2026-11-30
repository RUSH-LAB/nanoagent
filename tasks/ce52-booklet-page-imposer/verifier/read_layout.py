from pathlib import Path

from . import pin_document
from .checks import expected_read, plain, read_json, result, task_problem, token_ok


def verify_input(value):
    return pin_document.verify_input(value)


def verify_output(input_value, output_value, workspace):
    task, read = plain(input_value), plain(output_value)
    problem = task_problem(task)
    if problem:
        return result(False, problem)
    if not isinstance(read, dict) or set(read) != {"run", "task", "padded_pages", "sheet_count"} or not token_ok(read["run"]):
        return result(False, "malformed layout read")
    if read != expected_read(task, read["run"]):
        return result(False, "padding or sheet count differs from booklet rules")
    saved, problem = read_json(Path(workspace) / "booklets" / (read["run"] + ".read.json"))
    return result(not problem and saved == read, problem or "layout receipt comparison")
