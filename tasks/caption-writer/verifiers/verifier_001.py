"""Use case 001 of caption-writer: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/caption-writer/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'caption': 'green in bottom-left'}


def check(workspace):
    import json
    import re
    from pathlib import Path

    FIRST = [
        "WWGGWW",
        "WWGWWW",
        "WWGWWW",
        "WWGWWW",
        "WWGWWW",
        "WWGWWW",
    ]
    SECOND = [
        "WWGGWW",
        "WWWGWW",
        "WWWGWW",
        "WWWGWW",
        "WWWGWW",
        "WWWGWW",
    ]

    WORDS = ["black", "white", "red", "green", "blue", "yellow", "orange", "purple"]
    COLORS = dict(zip("KWRGBYOP", WORDS))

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
    for n in range(1, 7):
        REGIONS[f"row {n}"] = _box([n - 1], range(6))
        REGIONS[f"column {n}"] = _box(range(6), [n - 1])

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
        parts = [part.strip() for part in re.split(r",|\band\b", caption, flags=re.IGNORECASE)]
        parts = [part for part in parts if part]
        if not parts:
            return None, "the caption is empty"
        if len(parts) > 3:
            return None, f"the caption has {len(parts)} facts, more than 3"
        read = []
        for number, part in enumerate(parts, 1):
            fact = read_fact(part)
            if isinstance(fact, str):
                return None, f"fact {number} ({part!r}) is not a fact: {fact}"
            read.append(fact)
        return read, None

    def true_of(rows, fact):
        negated, color, region = fact
        seen = {COLORS[rows[row][column]] for row, column in REGIONS[region]}
        return (color in seen) != negated

    def wording(fact):
        negated, color, region = fact
        return f"{'no ' if negated else ''}{color} {region if region == 'anywhere' else 'in ' + region}"

    def failing(rows, read):
        return [wording(fact) for fact in read if not true_of(rows, fact)]

    path = Path(workspace) / "answer.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        return {"correct": False, "reason": "answer.json is missing or cannot be read"}
    except ValueError as e:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {e}"}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}
    if "refused" in data:
        return {"correct": False, "reason": "the answer contains a refused field"}
    if "caption" not in data:
        return {"correct": False, "reason": "answer.json has no caption field"}

    caption = data["caption"]
    if not isinstance(caption, str):
        return {"correct": False, "reason": "the caption field is not a string"}

    read, problem = read_caption(caption)
    if problem:
        return {"correct": False, "reason": problem}

    fails_first = failing(FIRST, read)
    if fails_first:
        return {
            "correct": False,
            "reason": f"the caption is not true of the first picture: {', '.join(fails_first)}",
        }

    fails_second = failing(SECOND, read)
    if not fails_second:
        return {
            "correct": False,
            "reason": "the caption is also true of the second picture, so it does not tell them apart",
        }

    return {"correct": True, "reason": "the caption is true of the first picture and false of the second"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
