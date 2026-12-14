"""Offline evaluation of the claude-lsh variant's skill retrieval: no model calls, no cost.

For every use case of every task in tasks/, the case's prompt is the query and the case's own skill is the right
answer, among all the benchmark's skills. Compared:
  lsh    MinHash LSH (harnesses/claude-lsh/find_skill_server.py): only the skills sharing a band bucket with the
         query are compared with it (exact Jaccard of the word sets); with no candidate it falls back to all skills.
         Run for several signature sizes and rows per band, the variant's own setting marked *.
  exact  exact Jaccard against every skill (all pairs, the deterministic baseline).
  all    no retrieval: the agent reads every SKILL.md.
Run from the top of the benchmark checkout:  python3 reports/yt52/eval_skill_lsh.py
"""

import importlib.util
import json
import statistics
import time
from pathlib import Path

ROOT = Path.cwd()
spec = importlib.util.spec_from_file_location("fs", ROOT / "harnesses/claude-lsh/find_skill_server.py")
fs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fs)
DEFAULT = (fs.NUM_HASHES, fs.ROWS)

skills, owner = {}, {}
for path in sorted(ROOT.glob("tasks/*/skill/*/SKILL.md")):
    skills[path.parent.name] = (path, path.read_text(encoding="utf-8"))
    owner[path.parts[-4]] = path.parent.name
cases = [(path.parts[-3], path.stem, json.loads(path.read_text(encoding="utf-8"))["prompt"]) for path in sorted(ROOT.glob("tasks/*/use-cases/*.json")) if path.parts[-3] in owner]
n, total = len(cases), len(skills)
print(f"{total} skills, {n} use cases (each case's prompt is a query; its task's skill is the right answer)\n")
print(f"{'method':<22}{'recall@1':>16}{'no candidate':>14}{'compared/query':>16}{'ms/query':>10}")


def configure(hashes: int, rows: int) -> None:
    fs.NUM_HASHES, fs.ROWS, fs.BANDS = hashes, rows, hashes // rows
    fs.COEFFICIENTS = fs._coefficients()


for hashes, rows in [(128, 2), (256, 2), (512, 2), (256, 1)]:
    configure(hashes, rows)
    index = fs.Index(skills)
    hits = empty = 0
    compared, elapsed = [], 0.0
    for task, _, prompt in cases:
        start = time.perf_counter()
        _, found = index.candidates(prompt)
        best, fallback = index.search(prompt, top=1)
        elapsed += time.perf_counter() - start
        compared.append(total if fallback else len(found))
        empty += fallback
        hits += best[0][0] == owner[task]
    mark = "*" if (hashes, rows) == DEFAULT else " "
    print(f"{mark}lsh {hashes} hashes, r={rows:<4}{hits:>6}/{n} {100*hits/n:5.1f}%{empty:>14}{statistics.mean(compared):>12.1f} ({100*statistics.mean(compared)/total:.0f}%){1000*elapsed/n:>9.2f}")
configure(*DEFAULT)

index = fs.Index(skills)
hits, elapsed = 0, 0.0
for task, _, prompt in cases:
    start = time.perf_counter()
    query = fs.words(prompt)
    best = max(index.skills, key=lambda name: (len(query & index.skills[name][3]) / max(1, len(query | index.skills[name][3])), name))
    elapsed += time.perf_counter() - start
    hits += best == owner[task]
print(f"{' exact (all pairs)':<22}{hits:>6}/{n} {100*hits/n:5.1f}%{'-':>14}{total:>12} (100%){1000*elapsed/n:>9.2f}")

tokens = lambda text: len(text) / 4  # rough: about 4 characters per token
every = sum(tokens(text) for _, text in skills.values())
one = statistics.mean(tokens(skills[owner[task]][1]) for task, _, _ in cases)
print(f"\ninstructions the agent reads, ~tokens: one retrieved skill {one:,.0f}; every skill ({total}) {every:,.0f}, {every/one:.0f}x more")
