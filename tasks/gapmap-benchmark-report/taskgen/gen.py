"""Writes each case's results.csv from the student's logs (src/plugin/data/<dataset>/runs.json) and checks that every
plausible misreading changes some case's answer. Run from the repo root."""

import csv
import json
import sys
from pathlib import Path

TASK = Path("tasks/gapmap-benchmark-report")
DATA = Path("submissions/gapmap-benchmark-report/src/plugin/data")
sys.path.insert(0, str(TASK / "verifiers"))
import rules  # noqa: E402
from bench import line  # noqa: E402

# case: (the student's dataset, the fewest ok runs the prompt asks for)
CASES = {"001": ("small", 2), "002": ("standard", 3), "003": ("edge-cases", 3), "004": ("short-corpora", 2),
         "005": ("paper-runs", 4)}


def log(rows):
    """Runs as (method, corpus size, status, wall_ms, peak_mb, tokens), numbered R01... in order."""
    return [{"run_id": f"R{index:02d}", "method": m, "corpus_size": size, "status": status, "wall_ms": wall,
             "peak_mb": peak, "tokens": tokens} for index, (m, size, status, wall, peak, tokens) in enumerate(rows, 1)]


OWN = {
    # LSH's index overhead loses at 200 papers, it wins at 800, and ties naive on median tokens at 3200; the groups
    # have even run counts, so the lower median is not the mean of the middle two
    "short-corpora": log([
        ("naive", 200, "ok", 410, 180, 2100), ("lsh", 200, "ok", 520, 210, 1900),
        ("naive", 800, "ok", 2950, 390, 8400), ("lsh", 800, "ok", 1010, 300, 7100),
        ("naive", 3200, "ok", 21400, 1210, 30200), ("lsh", 3200, "ok", 4400, 820, 30200),
        ("naive", 200, "ok", 396, 176, 2080), ("lsh", 200, "ok", 498, 205, 1880),
        ("naive", 800, "failed", 900, 120, 1000), ("lsh", 800, "ok", 1046, 312, 7180),
        ("naive", 3200, "ok", 20800, 1190, 30100), ("lsh", 3200, "ok", 4310, 805, 30150),
        ("naive", 800, "ok", 3010, 402, 8460), ("naive", 800, "ok", 2890, 385, 8390),
        ("lsh", 200, "ok", 505, 199, 1920), ("naive", 200, "ok", 402, 182, 2120),
        ("lsh", 800, "ok", 990, 296, 7050), ("naive", 3200, "ok", 21900, 1230, 30400),
        ("lsh", 3200, "ok", 4520, 830, 30300), ("lsh", 800, "ok", 1022, 305, 7120)]),
    # five runs a method per size, some crashed: at 40000 naive kept 3 ok runs; at 10000 the speedup rounds half up
    "paper-runs": log([
        ("naive", 10000, "ok", 1005, 640, 52000), ("lsh", 10000, "ok", 200, 410, 31000),
        ("naive", 40000, "ok", 16800, 2400, 208000), ("lsh", 40000, "ok", 1650, 1300, 121000),
        ("naive", 10000, "ok", 1012, 652, 52300), ("lsh", 10000, "ok", 198, 405, 30900),
        ("naive", 40000, "failed", 30000, 4096, 90000), ("lsh", 40000, "ok", 1700, 1320, 122500),
        ("naive", 10000, "ok", 990, 633, 51800), ("lsh", 10000, "failed", 12000, 2048, 5000),
        ("naive", 40000, "ok", 17100, 2450, 209000), ("lsh", 40000, "ok", 1610, 1290, 120400),
        ("naive", 10000, "ok", 1001, 645, 52100), ("lsh", 10000, "ok", 203, 412, 31200),
        ("naive", 40000, "failed", 30000, 4096, 95000), ("lsh", 40000, "ok", 1680, 1310, 121800),
        ("naive", 10000, "ok", 1030, 660, 52600), ("lsh", 10000, "ok", 200, 408, 31050),
        ("naive", 40000, "ok", 16500, 2380, 207500), ("lsh", 40000, "ok", 1720, 1335, 123000)]),
}
FIELDS = ["run_id", "method", "corpus_size", "status", "wall_ms", "peak_mb", "tokens"]


def mutant(name):
    """rules.report with one rule misread."""
    def run(runs, min_runs):
        median, speed, ok_only, beats = rules.lower_median, rules.speedup_pct, True, lambda a, b: a < b
        if name == "upper median":
            median = lambda v: sorted(v)[len(v) // 2]  # noqa: E731
        if name == "speedup truncated":
            speed = lambda n, s: 100 * n // s  # noqa: E731
        if name == "failed runs counted":
            ok_only = False
        if name == "tie wins":
            beats = lambda a, b: a <= b  # noqa: E731
        kept = [r for r in runs if r["status"] == "ok" or not ok_only]
        rows = []
        sizes = sorted({r["corpus_size"] for r in (kept if name == "sizes from ok runs" else runs)})
        for size in sizes:
            summary = {}
            for method in rules.METHODS:
                group = [r for r in kept if r["corpus_size"] == size and r["method"] == method]
                enough = len(group) >= min_runs or name == "min runs ignored" and group
                summary[method] = {"runs": len(group), **{m: median([r[m] for r in group]) if enough else None
                                                          for m in rules.METRICS}}
            both = summary["naive"]["wall_ms"] is not None and summary["lsh"]["wall_ms"] is not None
            rows.append({"corpus_size": size, **summary,
                         "speedup_pct": speed(summary["naive"]["wall_ms"], summary["lsh"]["wall_ms"]) if both else None,
                         "lsh_wins": both and all(beats(summary["lsh"][m], summary["naive"][m]) for m in rules.METRICS)})
        return rows
    return run


MISTAKES = ["upper median", "speedup truncated", "failed runs counted", "tie wins", "sizes from ok runs",
            "min runs ignored"]
caught = {m: [] for m in MISTAKES}
for case, (dataset, min_runs) in CASES.items():
    runs = OWN.get(dataset) or json.loads((DATA / dataset / "runs.json").read_text(encoding="utf-8"))["runs"]
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "results.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.DictWriter(handle, FIELDS)
        out.writeheader()
        out.writerows(runs)
    right = [line(row) for row in rules.report(runs, min_runs)]
    print(case, dataset, min_runs, *right, sep="\n  ")
    for m in MISTAKES:
        if [line(row) for row in mutant(m)(runs, min_runs)] != right:
            caught[m].append(case)
print(caught)
