"""Use case 001 of open-ended-rubric-grading: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/open-ended-rubric-grading/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the plugin's own rule, not by equality: EXPECTED is
one correct answer. The receipt the answer names must hash to its id and hold one grade per criterion; each
criterion's score must be within 1 of at least one of the five teachers' scores, and the total must fall within
the range of the five teachers' totals.
"""

import sys
import pathlib

EXPECTED = {
    "answer.json": {"receipt_ids": ["fcf7763e1dab9b05f6efb12a4ba4fe9e222bfb08d9c23987276afb6dbffe3017"]},
    "grading-receipts/fcf7763e1dab9b05f6efb12a4ba4fe9e222bfb08d9c23987276afb6dbffe3017.json": {
        "nonce": "49319e49851f46b6b2983b765066e249",
        "batch": {
            "selection": {"student_id": "S1", "question_id": "NQ001"},
            "responses": [
                {
                    "question_id": "NQ001",
                    "grades": [
                        {"criterion": 1, "score": 3, "justification": "Valid advantage of last-to-first traversal stated"},
                        {"criterion": 2, "score": 3, "justification": "Correct comparison with doubly linked list"},
                        {"criterion": 3, "score": 3, "justification": "Accurate traversal and looping terminology used"},
                        {"criterion": 4, "score": 4, "justification": "Concise, clear, and logically structured answer"},
                        {"criterion": 5, "score": 2, "justification": "Continuous looping as a generic use case"},
                    ],
                }
            ],
        },
    },
}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import hashlib
    import json
    import re
    from pathlib import Path

    teachers = {1: [4, 3, 4, 2, 3], 2: [4, 4, 4, 2, 2], 3: [3, 4, 3, 3, 2], 4: [4, 4, 4, 4, 2], 5: [1, 2, 1, 3, 2]}
    totals = [sum(column) for column in zip(*teachers.values())]

    def bad(reason):
        return {"correct": False, "reason": reason}

    root = Path(workspace).resolve()
    try:
        answer = json.loads((root / "answer.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return bad(f"answer.json is missing or not JSON: {exc}")
    if not isinstance(answer, dict) or set(answer) != {"receipt_ids"}:
        return bad("answer.json must be an object with only receipt_ids")
    receipt_ids = answer["receipt_ids"]
    if not isinstance(receipt_ids, list) or len(receipt_ids) != 1:
        return bad("receipt_ids must hold exactly one receipt id")
    receipt_id = receipt_ids[0]
    if not isinstance(receipt_id, str) or not re.fullmatch(r"[0-9a-f]{64}", receipt_id):
        return bad("the receipt id must be 64 lowercase hex characters")

    directory = root / "grading-receipts"
    path = directory / f"{receipt_id}.json"
    if directory.resolve() != directory or path.resolve() != path or not path.is_file():
        return bad(f"grading-receipts/{receipt_id}.json is missing or not a regular file")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != receipt_id:
        return bad("the receipt's bytes do not hash to its id")
    try:
        batch = json.loads(data)["batch"]
        selection = batch["selection"]
        responses = batch["responses"]
    except (ValueError, KeyError, TypeError) as exc:
        return bad(f"the receipt is not a JSON object with a batch of selection and responses: {exc}")
    if selection != {"student_id": "S1", "question_id": "NQ001"}:
        return bad("the receipt's selection must be student S1, question NQ001")
    if not isinstance(responses, list) or len(responses) != 1:
        return bad("the receipt must hold exactly one response")
    response = responses[0]
    if not isinstance(response, dict) or response.get("question_id") != "NQ001" or "grades" not in response:
        return bad("the response must be for NQ001 and hold grades")
    grades = response["grades"]
    if not isinstance(grades, list) or len(grades) != 5:
        return bad("the response must hold exactly five grades")
    scores = {}
    for grade in grades:
        if not isinstance(grade, dict) or set(grade) != {"criterion", "score", "justification"}:
            return bad("each grade must have exactly criterion, score and justification")
        criterion, score, justification = grade["criterion"], grade["score"], grade["justification"]
        if type(criterion) is not int or criterion not in teachers or criterion in scores:
            return bad("each criterion 1 through 5 must be graded exactly once")
        if type(score) is not int or score not in (1, 2, 3, 4):
            return bad(f"criterion {criterion} must have an integer score from 1 to 4")
        if not isinstance(justification, str) or not justification.strip():
            return bad(f"criterion {criterion} requires a justification")
        scores[criterion] = score

    for criterion, score in sorted(scores.items()):
        if not any(abs(score - teacher) <= 1 for teacher in teachers[criterion]):
            return bad(f"criterion {criterion} score {score} is not within 1 of any teacher")
    total = sum(scores.values())
    if not min(totals) <= total <= max(totals):
        return bad(f"total {total} is outside the teachers' range {min(totals)}-{max(totals)}")
    return {"correct": True, "reason": f"every criterion within 1 of a teacher; total {total} in {min(totals)}-{max(totals)}"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
