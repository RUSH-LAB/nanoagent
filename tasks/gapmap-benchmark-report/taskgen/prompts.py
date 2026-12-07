"""Writes gapmap-benchmark-report's use cases and verifiers. Run from the repo root after gen.py."""

import json
from pathlib import Path

TASK = Path("tasks/gapmap-benchmark-report")
CASES = {
    "001": (2, "Here's results.csv from the quick benchmark I ran on the small paper set, LSH pipeline vs the naive "
               "all-pairs baseline. Can you summarize it per corpus size? Two good runs per method is enough for this "
               "one."),
    "002": (3, "The overnight benchmark finished, results are in results.csv. I want the usual summary for each corpus "
               "size: medians, speedup, and whether LSH actually beats naive. Don't trust anything with fewer than 3 "
               "successful runs."),
    "003": (3, "Can you summarize this benchmark log? It's the edge-case set and a bunch of runs crashed. Need at "
               "least 3 ok runs per method before a number counts."),
    "004": (2, "I ran LSH vs naive on some small corpora to see where LSH starts paying off (results.csv). Is it "
               "already faster at 200 papers? Give me the per-size summary. 2 successful runs per method is enough."),
    "005": (4, "summarize results.csv for me, LSH vs naive at each corpus size. this is the big run for the paper (10k "
               "and 40k papers, 5 runs each) so require at least 4 ok runs per method"),
}
VERIFIER = '''"""Use case {case} of gapmap-benchmark-report: the per-size summary of its results.csv, counting a method at a size
only with at least {min_runs} ok runs."""

from bench import answer, check_answer

MIN_RUNS = {min_runs}  # the fewest ok runs per method the prompt asks for
EXPECTED = answer("{case}", MIN_RUNS)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (min_runs, prompt) in CASES.items():
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py",
            "files": {"results.csv": f"use-cases/files/{case}/results.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, min_runs=min_runs),
                                                            encoding="utf-8")
