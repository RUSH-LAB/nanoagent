"""Use case 001 of tool-index-selector: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/tool-index-selector/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'task': {'index': 'tests/fixtures/index.json',
                          'requests': 'tests/fixtures/requests.json',
                          'size': 5},
                 'run': 'e66de51e8e2d7a25',
                 'picks': [{'request': 'r01', 'tool': 'send_email'},
                           {'request': 'r02', 'tool': 'send_email'},
                           {'request': 'r03', 'tool': 'create_event'},
                           {'request': 'r04', 'tool': 'create_event'},
                           {'request': 'r05', 'tool': 'convert_currency'},
                           {'request': 'r06', 'tool': 'convert_currency'},
                           {'request': 'r07', 'tool': 'resize_image'},
                           {'request': 'r08', 'tool': 'resize_image'},
                           {'request': 'r09', 'tool': 'translate_text'},
                           {'request': 'r10', 'tool': 'translate_text'}]},
 'reports/e66de51e8e2d7a25/run.json': {'run': 'e66de51e8e2d7a25'},
 'reports/e66de51e8e2d7a25/task.json': {'run': 'e66de51e8e2d7a25',
                                        'index': 'tests/fixtures/index.json',
                                        'requests': 'tests/fixtures/requests.json',
                                        'size': 5,
                                        'sha256': '8e2bec268956c98ad656d0367f5af8bc8085af0875e57d264cb237d68e002322'},
 'reports/e66de51e8e2d7a25/picks.json': {'picks': {'r01': 'send_email',
                                                   'r02': 'send_email',
                                                   'r03': 'create_event',
                                                   'r04': 'create_event',
                                                   'r05': 'convert_currency',
                                                   'r06': 'convert_currency',
                                                   'r07': 'resize_image',
                                                   'r08': 'resize_image',
                                                   'r09': 'translate_text',
                                                   'r10': 'translate_text'},
                                         'task': {'index': 'tests/fixtures/index.json',
                                                  'requests': 'tests/fixtures/requests.json',
                                                  'size': 5}}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    wanted_task = {
        "index": "tests/fixtures/index.json",
        "requests": "tests/fixtures/requests.json",
        "size": 5,
    }
    wanted_picks = [
        ("r01", "send_email"),
        ("r02", "send_email"),
        ("r03", "create_event"),
        ("r04", "create_event"),
        ("r05", "convert_currency"),
        ("r06", "convert_currency"),
        ("r07", "resize_image"),
        ("r08", "resize_image"),
        ("r09", "translate_text"),
        ("r10", "translate_text"),
    ]
    wanted_map = dict(wanted_picks)

    def fail(message):
        return {"correct": False, "reason": message}

    root = Path(workspace)

    # answer.json
    answer_path = root / "answer.json"
    if not answer_path.is_file():
        return fail("missing answer.json")
    if answer_path.stat().st_size > 4_000_000:
        return fail("answer.json is too large")
    try:
        answer = json.loads(answer_path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError):
        return fail("answer.json is not JSON")
    if not isinstance(answer, dict):
        return fail("answer.json is not a JSON object")
    if "refused" in answer:
        return fail("answer.json refuses the task")

    submitted_task = answer.get("task")
    if not isinstance(submitted_task, dict):
        return fail("answer.json task is not an object")
    got_task = {key: submitted_task.get(key) for key in wanted_task}
    if got_task != wanted_task:
        return fail(f"answer.json task is {got_task}, not {wanted_task}")

    picks = answer.get("picks")
    if not isinstance(picks, list):
        return fail("answer.json picks is not a list")
    got_picks = []
    for item in picks:
        if not isinstance(item, dict):
            return fail("answer.json holds a pick that is not an object")
        got_picks.append((item.get("request"), item.get("tool")))
    if got_picks != wanted_picks:
        return fail("answer.json picks are not the ten labelled tools, in the requests file's order")

    run = answer.get("run")
    if not isinstance(run, str) or not re.fullmatch(r"[0-9a-f]{16}", run):
        return fail(f"{run!r} is not a run token (16 hex digits)")

    base = root / "reports" / run

    # run.json
    marker_path = base / "run.json"
    if not marker_path.is_file():
        return fail(f"missing {marker_path}")
    if marker_path.stat().st_size > 4_000_000:
        return fail(f"{marker_path} is too large")
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError):
        return fail(f"{marker_path} is not JSON")
    if not isinstance(marker, dict) or marker.get("run") != run:
        return fail(f"{marker_path} is not the marker of run {run}")

    # task.json
    receipt_path = base / "task.json"
    if not receipt_path.is_file():
        return fail(f"missing {receipt_path}")
    if receipt_path.stat().st_size > 4_000_000:
        return fail(f"{receipt_path} is too large")
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError):
        return fail(f"{receipt_path} is not JSON")
    if not isinstance(receipt, dict):
        return fail(f"{receipt_path} is not a JSON object")
    receipt_task = {key: receipt.get(key) for key in wanted_task}
    if receipt.get("run") != run or receipt_task != wanted_task:
        return fail(f"{receipt_path} is not read_task's receipt for this task and run")

    # picks.json
    saved_path = base / "picks.json"
    if not saved_path.is_file():
        return fail(f"missing {saved_path}")
    if saved_path.stat().st_size > 4_000_000:
        return fail(f"{saved_path} is too large")
    try:
        saved = json.loads(saved_path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError):
        return fail(f"{saved_path} is not JSON")
    if not isinstance(saved, dict):
        return fail(f"{saved_path} is not a JSON object")
    if not isinstance(saved.get("picks"), dict) or not isinstance(saved.get("task"), dict):
        return fail(f"{saved_path} was altered after report_picks: it must hold task and picks")
    if saved["task"] != wanted_task:
        return fail(f"{saved_path} is not the saved report for this task")
    if saved["picks"] != wanted_map:
        return fail(f"{saved_path} was altered after report_picks: saved picks differ")

    return {"correct": True, "reason": "All checks hold: 10/10 requests picked from the 5-tool index."}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
