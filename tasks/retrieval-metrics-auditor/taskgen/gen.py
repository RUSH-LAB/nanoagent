"""Writes tasks/retrieval-metrics-auditor from the student's runs.json: python3 gen.py <repo>.
Each case is one run, saved as the eval harness's per-query output (results.jsonl or results.csv). The verifier
recomputes the metrics with metrics.py; this script checks them against the student's metrics() and that each
plausible mistake changes some case's answer."""

import csv
import json
import math
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/retrieval-metrics-auditor"
OUT = REPO / "tasks/retrieval-metrics-auditor"
HERE = Path(__file__).resolve().parent
RUNS = {run["run_id"]: run for run in json.loads((STUDENT / "src/plugin/data/runs.json").read_text())["runs"]}
CASES = json.loads((HERE / "cases.json").read_text())

VERIFIER = '''"""Verifier for retrieval-metrics-auditor case {n}: the metrics of {run} from its per-query output, {name}
(metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("{n}", "{name}")


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "metrics.py", OUT / "verifiers/metrics.py")
sys.path[:0] = [str(OUT / "verifiers"), str(STUDENT), str(STUDENT / "src")]
import metrics  # noqa: E402
from plugin.runs import metrics as student  # noqa: E402

for n, spec in CASES.items():
    run = RUNS[spec["run"]]
    assert run["k"] == 5 and all(len(row["retrieved"]) <= 5 for row in run["queries"])
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    name = spec["file"]
    if name.endswith(".jsonl"):
        (folder / name).write_text("".join(json.dumps(row) + "\n" for row in run["queries"]), encoding="utf-8")
    else:
        with open(folder / name, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["query_id", "retrieved", "relevant", "latency_ms"])
            for row in run["queries"]:
                writer.writerow([row["query_id"], " ".join(row["retrieved"]), " ".join(row["relevant"]), row["latency_ms"]])
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py", "files": {name: f"use-cases/files/{n}/{name}"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, run=spec["run"], name=name), encoding="utf-8")
    got = metrics.answer(n, name)
    ref = student(run["run_id"], 5, run["queries"])
    want = [f"Queries: {ref.queries_total}", f"Evaluated: {ref.queries_evaluated}", f"Recall@5: {ref.recall_at_k:.4f}",
            f"Precision@5: {ref.precision_at_k:.4f}", f"MRR: {ref.mrr:.4f}", f"Hit rate: {ref.hit_rate:.4f}",
            f"Empty rate: {ref.empty_rate:.4f}", f"Latency p50 ms: {ref.latency_p50_ms}", f"Latency p95 ms: {ref.latency_p95_ms}"]
    assert got == want, (n, got, want)
    print(n, got)


def wrong(rows, *, all_queries=False, by_retrieved=False, empty_evaluated=False, interpolate=False):
    pool = rows if all_queries else [r for r in rows if r["relevant"]]
    rec, pre, rr, hit = [], [], [], []
    for r in pool:
        found = len(set(r["retrieved"]) & set(r["relevant"]))
        rec.append(found / len(r["relevant"]) if r["relevant"] else 0)
        pre.append(found / (len(r["retrieved"]) or 1) if by_retrieved else found / 5)
        rank = next((i for i, e in enumerate(r["retrieved"], 1) if e in r["relevant"]), None)
        rr.append(1 / rank if rank else 0)
        hit.append(bool(rank))
    empties = [r for r in (pool if empty_evaluated else rows)]
    lat = sorted(r["latency_ms"] for r in rows)

    def pct(p):
        if not interpolate:
            return lat[max(1, math.ceil(p / 100 * len(lat))) - 1]
        x = p / 100 * (len(lat) - 1)
        low = math.floor(x)
        return round(lat[low] + (lat[min(low + 1, len(lat) - 1)] - lat[low]) * (x - low), 6)

    mean = lambda v: round(sum(v) / len(v), 4)  # noqa: E731
    return [f"Recall@5: {mean(rec):.4f}", f"Precision@5: {mean(pre):.4f}", f"MRR: {mean(rr):.4f}",
            f"Hit rate: {mean(hit):.4f}", f"Empty rate: {mean([not r['retrieved'] for r in empties]):.4f}",
            f"Latency p50 ms: {pct(50)}", f"Latency p95 ms: {pct(95)}"]


for mistake in ["all_queries", "by_retrieved", "empty_evaluated", "interpolate"]:
    changed = [n for n, spec in CASES.items()
               if wrong(RUNS[spec["run"]]["queries"], **{mistake: True}) != metrics.answer(n, spec["file"])[2:]]
    print(f"{mistake}: changes cases {changed}")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
