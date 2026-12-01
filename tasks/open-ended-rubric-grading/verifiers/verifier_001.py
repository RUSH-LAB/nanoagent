"""Use case 001 of open-ended-rubric-grading: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/open-ended-rubric-grading/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'answer.json': {'receipt_ids': ['6cb244a52b60c9aae1f14c49d6f998c00fbffc7accaf8ec087f1edef1cae9dc5']},
 'grading-receipts/6cb244a52b60c9aae1f14c49d6f998c00fbffc7accaf8ec087f1edef1cae9dc5.json': {'nonce': 'd008806da6be4d49a3b5754a8875905b',
                                                                                            'batch': {'selection': {'student_id': 'S1',
                                                                                                                    'question_id': 'NQ001'},
                                                                                                      'responses': [{'question_id': 'NQ001',
                                                                                                                     'grades': [{'criterion': 1,
                                                                                                                                 'score': 3,
                                                                                                                                 'justification': 'Efficient '
                                                                                                                                                  'last-to-first '
                                                                                                                                                  'traversal '
                                                                                                                                                  'stated '
                                                                                                                                                  'accurately.'},
                                                                                                                                {'criterion': 2,
                                                                                                                                 'score': 3,
                                                                                                                                 'justification': 'Correctly '
                                                                                                                                                  'contrasts '
                                                                                                                                                  'circular '
                                                                                                                                                  'with '
                                                                                                                                                  'doubly '
                                                                                                                                                  'linked '
                                                                                                                                                  'list.'},
                                                                                                                                {'criterion': 3,
                                                                                                                                 'score': 3,
                                                                                                                                 'justification': 'Uses '
                                                                                                                                                  'accurate '
                                                                                                                                                  'traversal '
                                                                                                                                                  'and '
                                                                                                                                                  'linkage '
                                                                                                                                                  'terminology.'},
                                                                                                                                {'criterion': 4,
                                                                                                                                 'score': 3,
                                                                                                                                 'justification': 'Concise '
                                                                                                                                                  'and '
                                                                                                                                                  'logically '
                                                                                                                                                  'ordered '
                                                                                                                                                  'single '
                                                                                                                                                  'sentence.'},
                                                                                                                                {'criterion': 5,
                                                                                                                                 'score': 3,
                                                                                                                                 'justification': 'Continuous '
                                                                                                                                                  'looping '
                                                                                                                                                  'implies '
                                                                                                                                                  'a '
                                                                                                                                                  'valid '
                                                                                                                                                  'use '
                                                                                                                                                  'case.'}]}]}}}


def check(workspace):
    import json
    import hashlib
    from pathlib import Path

    def wrong(reason):
        return {"correct": False, "reason": reason}

    root = Path(workspace).resolve()
    answer_path = root / "answer.json"

    if not answer_path.exists():
        return wrong("answer.json is missing")

    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except (OSError, ValueError):
        return wrong("answer.json is not valid JSON")

    if isinstance(answer, dict) and answer.get("refused"):
        return wrong("answer.json contains 'refused'")

    if not isinstance(answer, dict) or "receipt_ids" not in answer:
        return wrong("answer.json lacks 'receipt_ids'")

    receipt_ids = answer["receipt_ids"]
    if not isinstance(receipt_ids, list) or len(receipt_ids) != 1:
        return wrong("receipt_ids must contain exactly one receipt_id")
    if not all(isinstance(x, str) and len(x) == 64 and all(c in "0123456789abcdef" for c in x) for x in receipt_ids):
        return wrong("receipt_ids must be a list of 64-character hex strings")

    receipt_id = receipt_ids[0]
    receipt_dir = root / "grading-receipts"
    receipt_path = receipt_dir / f"{receipt_id}.json"

    if not receipt_path.exists():
        return wrong(f"grading receipt {receipt_id}.json is missing")

    try:
        receipt_bytes = receipt_path.read_bytes()
    except OSError:
        return wrong("grading receipt could not be read")

    if hashlib.sha256(receipt_bytes).hexdigest() != receipt_id:
        return wrong("grading receipt contents changed (SHA-256 mismatch)")

    try:
        receipt = json.loads(receipt_bytes.decode("utf-8"))
    except ValueError:
        return wrong("grading receipt file is not valid JSON")

    # Basic structure checks (mirroring verifier's expectations)
    batch = receipt.get("batch")
    if not isinstance(batch, dict):
        return wrong("receipt lacks 'batch'")

    selection = batch.get("selection")
    if not isinstance(selection, dict) or selection.get("student_id") != "S1" or selection.get("question_id") != "NQ001":
        return wrong("receipt selection must be S1 / NQ001")

    responses = batch.get("responses")
    if not isinstance(responses, list) or len(responses) != 1:
        return wrong("receipt must contain exactly one response")
    response = responses[0]
    if not isinstance(response, dict) or response.get("question_id") != "NQ001":
        return wrong("response question_id must be NQ001")

    grades = response.get("grades")
    if not isinstance(grades, list) or len(grades) != 5:
        return wrong("response must have exactly 5 grades")

    criteria_seen = set()
    total = 0
    for grade in grades:
        if not isinstance(grade, dict):
            return wrong("grade entry must be an object")
        if not isinstance(grade.get("criterion"), int):
            return wrong("grade criterion must be an integer")
        if grade["criterion"] not in {1, 2, 3, 4, 5}:
            return wrong("grade criterion out of range 1-5")
        if grade["criterion"] in criteria_seen:
            return wrong("duplicate criterion ID")
        criteria_seen.add(grade["criterion"])

        score = grade.get("score")
        if not isinstance(score, int) or score not in {1, 2, 3, 4}:
            return wrong("grade score must be an integer from 1 to 4")
        total += score

        just = grade.get("justification")
        if not isinstance(just, str) or not just.strip():
            return wrong("grade justification must be a non-empty string")

    if criteria_seen != {1, 2, 3, 4, 5}:
        return wrong("grades must cover criteria 1 through 5 exactly once")

    # The task requires the recorded total to be 15; both accepted answers use all 3s
    if total != 15:
        return wrong("total score must be 15")
    if any(g["score"] != 3 for g in grades):
        return wrong("each criterion must be scored 3 to achieve the required total and match the accepted pattern")

    return {"correct": True, "reason": "submission matches the verifier's rules"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
