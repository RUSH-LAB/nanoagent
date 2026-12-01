"""Use case 001 of mbpp-verified-solver: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/mbpp-verified-solver/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'answer.json': {'task_id': 11,
                 'code': 'def remove_Occ(s,ch): \n'
                         '    for i in range(len(s)): \n'
                         '        if (s[i] == ch): \n'
                         '            s = s[0 : i] + s[i + 1:] \n'
                         '            break\n'
                         '    for i in range(len(s) - 1,-1,-1):  \n'
                         '        if (s[i] == ch): \n'
                         '            s = s[0 : i] + s[i + 1:] \n'
                         '            break\n'
                         '    return s '},
 'runs/11/40106cf3ba07e5e6a0eb9caa5c0626db1f59914ea2fb3c23b168eb6b2f649013.json': {'all_passed': True,
                                                                                   'code_sha256': '40106cf3ba07e5e6a0eb9caa5c0626db1f59914ea2fb3c23b168eb6b2f649013',
                                                                                   'load_error': '',
                                                                                   'passed': 3,
                                                                                   'results': [{'error': '',
                                                                                                'passed': True,
                                                                                                'test': 'assert '
                                                                                                        'remove_Occ("hello","l") '
                                                                                                        '== '
                                                                                                        '"heo"'},
                                                                                               {'error': '',
                                                                                                'passed': True,
                                                                                                'test': 'assert '
                                                                                                        'remove_Occ("abcda","a") '
                                                                                                        '== '
                                                                                                        '"bcd"'},
                                                                                               {'error': '',
                                                                                                'passed': True,
                                                                                                'test': 'assert '
                                                                                                        'remove_Occ("PHP","P") '
                                                                                                        '== '
                                                                                                        '"H"'}],
                                                                                   'task_id': 11,
                                                                                   'tests_sha256': '421bcb299f322bb6b0cbf71d1b98e2f7c6fc6521440b35f470a3096ce31aae6c',
                                                                                   'total': 3}}


def check(workspace):
    import hashlib
    import json
    from pathlib import Path

    expected_tests_sha256 = "421bcb299f322bb6b0cbf71d1b98e2f7c6fc6521440b35f470a3096ce31aae6c"
    answer_path = Path(workspace) / "answer.json"
    if not answer_path.is_file():
        return {"correct": False, "reason": "answer.json is missing"}

    try:
        answer = json.loads(answer_path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "answer refuses the task"}

    if answer.get("task_id") != 11:
        return {"correct": False, "reason": "task_id is not 11"}

    code = answer.get("code")
    if not isinstance(code, str) or not code.strip():
        return {"correct": False, "reason": "code is missing or empty"}

    digest = hashlib.sha256(code.encode("utf-8")).hexdigest()
    record_rel = f"runs/11/{digest}.json"
    record_path = Path(workspace) / record_rel

    if not record_path.is_file():
        return {
            "correct": False,
            "reason": "the submitted code was never run with run_tests (submit exactly the code you ran)",
        }

    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {"correct": False, "reason": "the run record is unreadable JSON"}

    if not isinstance(record, dict):
        return {"correct": False, "reason": "the run record is not a JSON object"}

    if record.get("task_id") != 11:
        return {"correct": False, "reason": "the run record's task_id differs"}

    if record.get("code_sha256") != digest:
        return {"correct": False, "reason": "the run record's code_sha256 differs"}

    if record.get("tests_sha256") != expected_tests_sha256:
        return {"correct": False, "reason": "the run record was not made with the official tests"}

    total = record.get("total")
    passed = record.get("passed")
    if total != 3:
        return {"correct": False, "reason": "the run record does not cover every official test"}

    if not isinstance(passed, int) or not 0 <= passed <= total:
        return {"correct": False, "reason": "the run record's passed value is invalid"}

    if passed != total:
        return {"correct": False, "reason": f"{passed}/{total} official asserts pass"}

    if record.get("load_error"):
        return {"correct": False, "reason": f"load_error: {record.get('load_error')}"}

    return {"correct": True, "reason": "all 3 official asserts pass"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
