"""Writes tasks/word-ladder: python3 gen.py <repo>. Each case asks for a shortest ladder between two words, said in
the message. The dictionary is the student's ENABLE four-letter list (verifier/words.py), copied into the verifiers
and, as dictionary.json, into the skill. The verifier recomputes the shortest length with ladder.py; this script
checks the unsolvable case against the student's puzzles and that each plausible mistake changes some case."""

import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/word-ladder"
OUT = REPO / "tasks/word-ladder"
HERE = Path(__file__).resolve().parent

CASES = {
    "001": {"start": "love", "end": "hate",
            "prompt": "Settling a bet with my partner: what's the shortest word ladder from LOVE to HATE, changing one "
                      "letter at a time?"},
    "002": {"start": "lion", "end": "bear", "ladder": ["lion", "loon", "loan", "lean", "bean", "bear"],
            "prompt": "My daughter turned LION into BEAR one letter at a time for her homework and got lion, loon, moon, "
                      "moan, mean, bean, bear. That's seven words. Is there a shorter ladder?"},
    "003": {"start": "fish", "end": "bird", "ladder": ["fish", "fist", "gist", "girt", "gird", "bird"],
            "prompt": "For our classroom word ladder wall I need FISH to BIRD, changing a single letter each step, in "
                      "as few words as possible. What's the ladder?"},
    "004": {"start": "aqua", "end": "hurl",
            "prompt": "I've been stuck for ages trying to get from AQUA to HURL in a word ladder. Is it even possible? "
                      "If it is, give me the shortest one."},
    "005": {"start": "ugly", "end": "nice",
            "prompt": "Word ladder challenge from my book club group chat: UGLY to NICE, one letter changed per step, "
                      "fewest words wins. What's the shortest you can find?"},
}

VERIFIER = '''"""Verifier for word-ladder case {n}: a shortest ladder from {start} to {end} (ladder.py)."""

from ladder import answer, check_answer

EXPECTED = answer("{start}", "{end}"{given})


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "ladder.py", OUT / "verifiers/ladder.py")
shutil.copy(STUDENT / "verifier/words.py", OUT / "verifiers/words.py")
sys.path.insert(0, str(OUT / "verifiers"))
import ladder  # noqa: E402
from words import WORDS  # noqa: E402

skill = OUT / "skill/solve-ladder/dictionary.json"
skill.write_text(json.dumps(sorted(WORDS)) + "\n", encoding="utf-8")
puzzles = {(p["start"], p["end"]): p for p in json.loads((STUDENT / "src/plugin/data/puzzles.json").read_text())}
for n, spec in CASES.items():
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py"}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, start=spec["start"], end=spec["end"],
                                                                       given=f", {spec['ladder']!r}" if "ladder" in spec else ""), encoding="utf-8")
    got = ladder.answer(spec["start"], spec["end"], spec.get("ladder"))
    known = puzzles.get((spec["start"], spec["end"]))
    if known:
        assert known["solvable"] == (got != ["No ladder"]) and (not known["solvable"] or known["optimal_length"] == len(got))
    print(n, got)

# The plausible mistake: stopping at the ladder the person already has, which is longer than the shortest.
ATTEMPT = {"002": ["lion", "loon", "moon", "moan", "mean", "bean", "bear"]}
for n, words in ATTEMPT.items():
    expected = ladder.answer(CASES[n]["start"], CASES[n]["end"], CASES[n].get("ladder"))
    assert all(w in WORDS for w in words) and len(words) > len(expected), (n, words, expected)
    print(f"the person's ladder {words} is longer than the shortest in case {n}")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
