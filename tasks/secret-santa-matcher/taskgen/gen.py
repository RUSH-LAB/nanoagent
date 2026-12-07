"""Writes tasks/secret-santa-matcher: python3 gen.py <repo>. Each case's exclusions come from what its message says
(couples and households both ways, last year's draw and requests one way). Checks that each plausible mistake
changes some case's answer."""

import itertools
import json
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = REPO / "tasks/secret-santa-matcher"
HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())

VERIFIER = '''"""Verifier for secret-santa-matcher case {n}: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = {people!r}
# (giver, receiver) pairs ruled out: {why}.
EXCLUDED = {excluded!r}
ONE_LOOP = {one_loop!r}
{aliases}EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED{alias_arg})
'''


def exclusions(spec, both_ways_last_year=False):
    pairs = []
    for group in [*spec["couples"], *spec["households"]]:
        pairs += [(a, b) for a, b in itertools.permutations(group, 2)]
    pairs += [tuple(pair) for pair in spec["last_year"].items()] + [tuple(pair) for pair in spec["requests"]]
    if both_ways_last_year:
        pairs += [(b, a) for a, b in spec["last_year"].items()]
    return sorted(set(pairs), key=lambda p: (spec["people"].index(p[0]), spec["people"].index(p[1])))


shutil.copy(HERE / "santa.py", OUT / "verifiers/santa.py")
sys.path.insert(0, str(OUT / "verifiers"))
import santa  # noqa: E402

for n, spec in CASES.items():
    why = "couples and households both ways; last year's draw and requests one way"
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, people=spec["people"], excluded=exclusions(spec), one_loop=spec["one_loop"], why=why,
        aliases=(f"# The message calls {spec['aliases_note']}: both are the names it gives.\nALIASES = {spec['aliases']!r}\n"
                 if spec.get("aliases") else ""),
        alias_arg=", ALIASES" if spec.get("aliases") else ""), encoding="utf-8")
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py"}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(n, santa.answer(spec["people"], exclusions(spec), spec["one_loop"]))

# Each mistake: does its reading make some case's possible/impossible verdict differ?
MISTAKES = {
    "last year ruled out both ways": lambda s: (exclusions(s, True), s["one_loop"]),
    "smaller loops allowed when one loop is asked": lambda s: (exclusions(s), False),
}
for name, mistake in MISTAKES.items():
    changed = []
    for n, spec in CASES.items():
        right = santa.solve(spec["people"], set(exclusions(spec)), spec["one_loop"]) is None
        excluded, one_loop = mistake(spec)
        if (santa.solve(spec["people"], set(excluded), one_loop) is None) != right:
            changed.append(n)
    print(f"{name}: changes cases {changed}")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
