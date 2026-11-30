"""Puts plugins.ANSWER_LOCATION, the sentence saying where to write answer.json, in every tasks/*/skill/*/SKILL.md,
in place of the sentence the generator wrote before it. Rerun it after tasks merge: ``.venv/bin/python benchmark/answer_location.py``.
A SKILL.md holding neither sentence fails it."""

from __future__ import annotations

import sys

from plugins import ANSWER_LOCATION, TASKS

OLD = "Write `answer.json` in the current directory: one JSON object of this shape, each `<...>` replaced by its value."


def main() -> int:
    skills = sorted(TASKS.glob("*/skill/*/SKILL.md"))
    changed = 0
    for path in skills:
        text = path.read_text(encoding="utf-8")
        if text.count(OLD) == 1 and ANSWER_LOCATION not in text:
            path.write_text(text.replace(OLD, ANSWER_LOCATION), encoding="utf-8")
            changed += 1
        elif text.count(ANSWER_LOCATION) != 1 or OLD in text:
            raise ValueError(f"{path} does not hold the answer-location sentence exactly once")
    print(f"{changed} of {len(skills)} SKILL.md changed; every one now says: {ANSWER_LOCATION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
