"""What every transcribe-exams verifier shares: the student's facts about the bundled August 2026 Algebra II Regents
(contract.py: QUESTION_PAGES; verifier/transcribe.py: PROMPT_ANCHORS and SUBQUESTION_ANCHORS, copied below), the
complete questions of a page range computed from them as the student's verifier does, and questions.json checked."""

import json
import re
from pathlib import Path

QUESTION_PAGES = {
    "1": [2], "2": [2], "3": [2], "4": [3], "5": [3], "6": [3], "7": [4], "8": [4], "9": [5], "10": [5], "11": [5],
    "12": [6], "13": [6], "14": [7], "15": [7], "16": [7], "17": [8], "18": [8], "19": [9], "20": [9], "21": [9],
    "22": [10], "23": [10], "24": [10], "25": [11], "26": [12], "27": [13], "28": [14], "29": [15], "30": [16],
    "31": [17], "32": [18], "33": [19], "34": [20], "35": [21], "36": [22, 23],
}
# Only these questions have distinct response prompts in the printed exam.
SUBQUESTION_ANCHORS = {
    "34": ("State the period", "State the amplitude", "represent the sinusoidal function"),
    "35": ("middle 95% of simulated proportions", "support the superintendent's concern"),
    "36": (
        "when Lubin poured it into the cup",
        "average rate of change in degrees per minute",
        "Interpret the value of the average rate of change",
        "reaches 120",
    ),
}
# Use prose fragments so symbol extraction, spacing, and chart layout do not affect the check.
PROMPT_ANCHORS = (
    "The expression",
    "Which statement is true about the graph",
    "An exponential function that contains the points",
    "A and B are two events",
    "is in the solution set",
    "Consider the recursive formula",
    "Antonella is solving a system",
    "is equivalent to",
    "Which statement is true for the graph",
    "The solution set to the equation",
    "The value of",
    "Mark purchased a new car",
    "their favorite subject",
    "For the polynomial",
    "in standard position",
    "The solution set to the equation",
    "ketchup packets",
    "A school counselor wants to estimate",
    "The sport of pickleball",
    "The solutions to",
    "The completely factored form",
    "Which function is odd",
    "What is the inverse",
    "has a period of",
    "a grocery store manager",
    "express the result in standard form",
    "Determine algebraically the zeros",
    "On the same set of axes",
    "in simplest",
    "The half-life of cesium",
    "Solve algebraically",
    "rounding values to the nearest thousandth",
    "Determine the quotient and remainder",
    "The sinusoidal function",
    "A principal wonders",
    "Lubin pours green tea",
)
OUTPUT = "questions.json"


def words(value):
    return " " + " ".join(re.findall(r"\w+", value.casefold())) + " "


def expected_file(start, end):
    """One right questions.json for pages start to end: each complete question with its anchors as its text."""
    questions = {str(number): {"prompt": anchor, "subquestions": list(SUBQUESTION_ANCHORS.get(str(number), ())),
                               "pages": QUESTION_PAGES[str(number)]}
                 for number, anchor in enumerate(PROMPT_ANCHORS, 1)
                 if all(start <= page <= end for page in QUESTION_PAGES[str(number)])}
    return {OUTPUT: json.dumps({"start_page": start, "end_page": end, "questions": questions}, indent=2) + "\n"}


def check_file(run, expected):
    want = json.loads(expected[OUTPUT])
    path = Path(run) / "workspace" / OUTPUT
    if not path.is_file():
        return {"correct": False, "reason": f"there is no {OUTPUT}"}
    try:
        saved = json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"{OUTPUT} is not JSON: {error}"}
    if not isinstance(saved, dict) or set(saved) != {"start_page", "end_page", "questions"}:
        return {"correct": False, "reason": f"{OUTPUT} is not an object of start_page, end_page and questions"}
    for key in ("start_page", "end_page"):
        if type(saved[key]) is not int or saved[key] != want[key]:
            return {"correct": False, "reason": f"{key} is {json.dumps(saved[key])}, not {want[key]}"}
    got = saved["questions"]
    if not isinstance(got, dict) or sorted(got) != sorted(want["questions"]):
        keys = sorted(got) if isinstance(got, dict) else got
        return {"correct": False, "reason": f"questions holds {keys}, not {sorted(want['questions'])}"}
    for number, model in want["questions"].items():
        question = got[number]
        if not isinstance(question, dict) or set(question) != {"prompt", "subquestions", "pages"}:
            return {"correct": False, "reason": f"question {number} is not an object of prompt, subquestions and pages"}
        if question["pages"] != model["pages"]:
            return {"correct": False, "reason": f"question {number} is on pages {question['pages']}, not {model['pages']}"}
        if not isinstance(question["prompt"], str) or words(model["prompt"]) not in words(question["prompt"]):
            return {"correct": False, "reason": f"question {number}'s prompt lacks its text {model['prompt']!r}"}
        parts = question["subquestions"]
        if not isinstance(parts, list) or len(parts) != len(model["subquestions"]):
            return {"correct": False, "reason": f"question {number} has {len(parts) if isinstance(parts, list) else parts} "
                                                f"subquestions, not {len(model['subquestions'])}"}
        for index, (part, anchor) in enumerate(zip(parts, model["subquestions"]), 1):
            if not isinstance(part, str) or words(anchor) not in words(part):
                return {"correct": False, "reason": f"subquestion {index} of question {number} lacks its text {anchor!r}"}
    return {"correct": True, "reason": f"{OUTPUT} holds exactly the complete questions"}
