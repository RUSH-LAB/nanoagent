"""A case's score lines, computed by the student's scoring.score_answers, and the check of a run's answer."""

import json
import re
from pathlib import Path

from contract import EvidenceGroup, PhraseAlternative, StudentAnswer
from scoring import score_answers

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def rubric(*groups):
    """A rubric from groups, each a list of alternatives, each a phrase, a list of phrases that must all occur, or
    (all_of, none_of)."""
    def alternative(given):
        if isinstance(given, str):
            return PhraseAlternative([given], [])
        if isinstance(given, tuple):
            return PhraseAlternative(list(given[0]), list(given[1]))
        return PhraseAlternative(list(given), [])

    return [EvidenceGroup([alternative(given) for given in group]) for group in groups]


def rubric_file(case, name):
    groups = json.loads((FILES / case / name).read_text(encoding="utf-8"))
    return [EvidenceGroup([PhraseAlternative(a["all_of"], a["none_of"]) for a in g["alternatives"]]) for g in groups]


def lines(answers, groups):
    """One `student: score` line per answer, in the order given; the score as a plain decimal."""
    grades = score_answers([StudentAnswer(student, text) for student, text in answers], groups)
    return [f"{grade.student_id}: {grade.score:g}" for grade in grades]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for line, want in zip(got, expected):
        student, _, score = want.rpartition(": ")
        name, _, number = line.rpartition(":")
        try:
            right = name.strip() == student and float(number) == float(score)
        except ValueError:
            right = False
        if not right:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every score is right"}
