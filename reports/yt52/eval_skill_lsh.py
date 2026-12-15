"""Offline evaluation of the claude-lsh variant's skill retrieval: no model calls, no cost.

For every use case of every task in tasks/, the case's prompt is the query and the case's own skill is the right
answer, among all the benchmark's skills. Compared:
  lsh    MinHash LSH (harnesses/claude-lsh/find_skill_server.py): only the skills sharing a band bucket with the
         query are compared with it (exact Jaccard of the word sets); with no candidate it falls back to all skills.
         Run for several signature sizes and rows per band, the variant's own setting marked *.
  exact  exact Jaccard against every skill (all pairs, the deterministic baseline).
  all    no retrieval: the agent reads every SKILL.md.
Run from the top of the benchmark checkout:  python3 reports/yt52/eval_skill_lsh.py
It prints the comparison and writes, beside this script, lsh_table.tex (the table) and lsh_numbers.tex (a macro for
every number, e.g. \\LshRecall, \\ExactRecall, \\LshComparedPct), so the report never types a number by hand.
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
rows_tex, macros = [], {}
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
    rows_tex.append(f"MinHash LSH, {hashes} hashes, {hashes // rows} bands of {rows}{' (used)' if mark == '*' else ''} & {100*hits/n:.1f}\\% & {statistics.mean(compared):.1f} ({100*statistics.mean(compared)/total:.0f}\\%) & {empty} & {1000*elapsed/n:.2f} \\\\")
    if mark == "*":
        macros.update(LshRecall=f"{100*hits/n:.1f}", LshHits=hits, LshCompared=f"{statistics.mean(compared):.1f}", LshComparedPct=f"{100*statistics.mean(compared)/total:.0f}", LshNoCandidate=empty, LshMs=f"{1000*elapsed/n:.2f}", LshHashes=hashes, LshBands=hashes // rows, LshRows=rows)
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
rows_tex.append(f"Exact Jaccard, all pairs & {100*hits/n:.1f}\\% & {total} (100\\%) & -- & {1000*elapsed/n:.2f} \\\\")
macros.update(ExactRecall=f"{100*hits/n:.1f}", ExactHits=hits, ExactMs=f"{1000*elapsed/n:.2f}")
print(f"{' exact (all pairs)':<22}{hits:>6}/{n} {100*hits/n:5.1f}%{'-':>14}{total:>12} (100%){1000*elapsed/n:>9.2f}")

tokens = lambda text: len(text) / 4  # rough: about 4 characters per token
every = sum(tokens(text) for _, text in skills.values())
one = statistics.mean(tokens(skills[owner[task]][1]) for task, _, _ in cases)
print(f"\ninstructions the agent reads, ~tokens: one retrieved skill {one:,.0f}; every skill ({total}) {every:,.0f}, {every/one:.0f}x more")

macros.update(SkillCount=total, CaseCount=n, OneSkillTokens=f"{one:,.0f}", AllSkillTokens=f"{every:,.0f}", AllSkillTimes=f"{every/one:.0f}")
here = Path(__file__).resolve().parent
(here / "lsh_numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()), encoding="utf-8")
(here / "lsh_table.tex").write_text(
    "\\begin{tabular}{lrrrr}\n\\toprule\nmethod & right skill picked & skills compared per query & no candidate (fallback) & ms per query \\\\\n\\midrule\n"
    + "\n".join(rows_tex) + "\n\\bottomrule\n\\end{tabular}\n", encoding="utf-8")
print("wrote", here / "lsh_numbers.tex", "and", here / "lsh_table.tex")
