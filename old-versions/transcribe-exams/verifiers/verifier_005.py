"""Use case 005 of transcribe-exams: does questions.json hold exactly the complete questions?

EXPECTED maps each complete question's number to its pages and its count of subquestions; questions.json must have exactly those keys, each with those pages, a non-empty prompt and that many non-empty subquestions.
"""

import json
from pathlib import Path

EXPECTED = {'26': {'pages': [12], 'subquestions': 0},
 '27': {'pages': [13], 'subquestions': 0},
 '28': {'pages': [14], 'subquestions': 0},
 '29': {'pages': [15], 'subquestions': 0},
 '30': {'pages': [16], 'subquestions': 0}}


def check(run):
    path = Path(run) / "workspace" / "questions.json"
    if not path.is_file():
        return {"correct": False, "reason": "there is no questions.json"}
    try:
        saved = json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"questions.json is not valid JSON: {error}"}
    if not isinstance(saved, dict):
        return {"correct": False, "reason": "questions.json is not an object keyed by question number"}
    if sorted(saved) != sorted(EXPECTED):
        return {"correct": False, "reason": f"questions.json has questions {sorted(saved)}, not {sorted(EXPECTED)}"}
    for number, want in EXPECTED.items():
        question = saved[number]
        if not isinstance(question, dict) or set(question) != {"prompt", "subquestions", "pages"}:
            return {"correct": False, "reason": f"question {number} is not an object of prompt, subquestions and pages"}
        if question["pages"] != want["pages"]:
            return {"correct": False, "reason": f"question {number} is on pages {question['pages']}, not {want['pages']}"}
        if not isinstance(question["prompt"], str) or not question["prompt"].strip():
            return {"correct": False, "reason": f"question {number} has no prompt"}
        parts = question["subquestions"]
        if not isinstance(parts, list) or any(not isinstance(part, str) or not part.strip() for part in parts):
            return {"correct": False, "reason": f"question {number}'s subquestions are not a list of non-empty strings"}
        if len(parts) != want["subquestions"]:
            return {"correct": False, "reason": f"question {number} has {len(parts)} subquestions, not {want['subquestions']}"}
    return {"correct": True, "reason": "questions.json holds exactly the complete questions with the right pages and parts"}
