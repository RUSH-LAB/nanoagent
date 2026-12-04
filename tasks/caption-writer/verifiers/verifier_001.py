"""Use case 001 of caption-writer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/caption-writer/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import re
import sys
from pathlib import Path

EXPECTED = {'caption': 'green in bottom-left'}


def check(run):
    # The case's pictures
    workspace = Path(run) / "workspace"
    first = [
        "WWGGWW",
        "WWGWWW",
        "WWGWWW",
        "WWGWWW",
        "WWGWWW",
        "WWGWWW"
    ]
    second = [
        "WWGGWW",
        "WWWGWW",
        "WWWGWW",
        "WWWGWW",
        "WWWGWW",
        "WWWGWW"
    ]

    # Verification logic copied from the task's verifier
    WORDS = ["black", "white", "red", "green", "blue", "yellow", "orange", "purple"]
    COLORS = dict(zip("KWRGBYOP", WORDS, strict=True))  # letter -> word
    SIDE = 6
    MOST_FACTS = 3

    def _box(rows, columns):
        return frozenset((row, column) for row in rows for column in columns)

    REGIONS = {
        "top-left": _box(range(3), range(3)),
        "top-right": _box(range(3), range(3, 6)),
        "bottom-left": _box(range(3, 6), range(3)),
        "bottom-right": _box(range(3, 6), range(3, 6)),
        "top half": _box(range(3), range(6)),
        "bottom half": _box(range(3, 6), range(6)),
        "left half": _box(range(6), range(3)),
        "right half": _box(range(6), range(3, 6)),
        "middle": _box(range(2, 4), range(2, 4)),
        "anywhere": _box(range(6), range(6)),
    }
    for _n in range(1, SIDE + 1):
        REGIONS[f"row {_n}"] = _box([_n - 1], range(6))
        REGIONS[f"column {_n}"] = _box(range(6), [_n - 1])

    def read_fact(text):
        words = text.lower().replace("-", " ").split()
        negated = words[:1] == ["no"]
        words = words[1:] if negated else words
        if words[-1:] == ["anywhere"] and words[-2:-1] != ["in"]:
            words = [*words[:-1], "in", "anywhere"]
        if len(words) < 3 or words[1] != "in":
            return "a fact is '<color> in <region>' or 'no <color> in <region>'"
        color = COLORS.get(words[0].upper(), words[0])
        place = " ".join(words[3:] if words[2] == "the" else words[2:])
        region = next((name for name in REGIONS if name.replace("-", " ") == place), None)
        if color not in WORDS:
            return f"{words[0]!r} is not a color"
        if region is None:
            return f"{place!r} is not a region"
        return negated, color, region

    def read_caption(caption):
        parts = [part.strip() for part in re.split(r",|\band\b", caption, flags=re.IGNORECASE) if part.strip()]
        if not parts:
            return None, "the caption is empty"
        if len(parts) > MOST_FACTS:
            return None, f"the caption has {len(parts)} facts, more than {MOST_FACTS}"
        read = []
        for number, part in enumerate(parts, 1):
            fact = read_fact(part)
            if isinstance(fact, str):
                return None, f"fact {number} ({part!r}) is not a fact: {fact}"
            read.append(fact)
        return read, None

    def wording(fact):
        negated, color, region = fact
        return f"{'no ' if negated else ''}{color} {region if region == 'anywhere' else 'in ' + region}"

    def true_of(rows, fact):
        negated, color, region = fact
        seen = {COLORS[rows[row][column]] for row, column in REGIONS[region]}
        return (color in seen) != negated

    def failing(rows, read):
        return [wording(fact) for fact in read if not true_of(rows, fact)]

    def _works(pictures_first, pictures_second, caption):
        read, problem = read_caption(caption)
        if problem is not None:
            return False
        # All facts must hold on first, at least one must fail on second
        return not failing(pictures_first, read) and bool(failing(pictures_second, read))

    # Read answer.json
    path = Path(workspace) / "answer.json"
    if not path.is_file():
        return {"correct": False, "reason": "answer.json is missing"}
    try:
        with open(path, "r", encoding="utf-8") as f:
            answer = json.load(f)
    except json.JSONDecodeError:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    # Refusal check
    if "refused" in answer:
        return {"correct": False, "reason": "the answer was refused"}

    if "caption" not in answer or not isinstance(answer["caption"], str):
        return {"correct": False, "reason": "answer.json must have a string 'caption' field"}

    caption = answer["caption"]
    if not _works(first, second, caption):
        reason = "the caption does not tell the pictures apart"
        # More specific reasons
        read, problem = read_caption(caption)
        if problem is not None:
            reason = problem
        else:
            first_fails = failing(first, read)
            second_fails = failing(second, read)
            if first_fails:
                reason = "the caption is not true of the first picture"
            elif not second_fails:
                reason = "the caption is also true of the second picture, so it does not tell them apart"
        return {"correct": False, "reason": reason}

    return {"correct": True, "reason": "the caption is true of the first picture and false of the second"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
