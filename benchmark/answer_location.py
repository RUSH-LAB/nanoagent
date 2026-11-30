"""Puts plugins.ANSWER_LOCATION, the clause saying where to write answer.json, in every tasks/*/skill/*/SKILL.md, in
place of the clause the generator wrote before it. Rerun it after tasks merge: ``.venv/bin/python benchmark/answer_location.py``.
Every SKILL.md must hold exactly one of the two clauses, or no file is changed."""

from __future__ import annotations

import sys

from plugins import ANSWER_LOCATION, TASKS

OLD = "Write `answer.json` in the current directory"


def main() -> int:
    skills = sorted(TASKS.glob("*/skill/*/SKILL.md"))
    texts = {path: path.read_text(encoding="utf-8") for path in skills}
    wrong = [str(path) for path, text in texts.items() if text.count(OLD) + text.count(ANSWER_LOCATION) != 1]
    if wrong:
        raise ValueError("these SKILL.md do not hold the answer-location clause exactly once: " + ", ".join(wrong))
    old = [path for path, text in texts.items() if OLD in text]
    for path in old:
        path.write_text(texts[path].replace(OLD, ANSWER_LOCATION), encoding="utf-8")
    print(f"{len(old)} of {len(skills)} SKILL.md changed; every one now says: {ANSWER_LOCATION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
