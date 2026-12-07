"""Writes llm-trace-auditor's five cases from the student's traces (src/plugin/data/traces.json): each attaches
runs.json, the trace's runs as the tracer exports them (ISO times), with the model prices in the message. Checks
that every case's answer is the student's audit and that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder> <the student's submission folder>
"""
import copy
import importlib
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

TASK, SUB = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(TASK / "verifiers")]
import runs as solver  # noqa: E402

sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.audit import audit as student_audit  # noqa: E402

TRACES = {t["trace_id"]: t for t in json.loads((SUB / "src/plugin/data/traces.json").read_text())["traces"]}
STARTS = ["2026-11-17T14:02:31.204+00:00", "2026-11-18T09:15:02.871+00:00", "2026-11-19T16:47:55.030+00:00",
          "2026-11-20T11:30:08.412+00:00", "2026-11-23T08:05:41.996+00:00"]

# (case, trace, prompt with {prices})
CASES = [
    ("001", "trace-02-retry",
     "Our code-explainer agent had a slow request this morning and I've attached its trace export. Can you audit it for me: latency, LLM calls, failures, tokens, cost, the slowest LLM call, the critical path and how deep the tree goes? {prices}"),
    ("002", "trace-04-parallel",
     "Attached is one trace from the RAG explainer where two retrievers run side by side. Please give me the full audit of it. {prices}"),
    ("003", "trace-05-judge",
     "This trace (attached) has the explanation call and then a second model grading it. I need the audit numbers for our cost review, including the total cost. {prices}"),
    ("004", "trace-06-failed",
     "Everything failed on this request and I want the post-mortem numbers. The trace export is attached. Can you audit it? {prices}"),
    ("005", "trace-07-nested",
     "Can you audit the batch run in the attached trace? It explains two snippets nested a couple of chains deep and then writes a report. I want latency, calls, failures, tokens, cost, slowest call, critical path and depth. {prices}"),
]


def price_text(prices, used):
    parts = [f"{p['model']} is ${p['input_per_million']:g} per million input tokens and ${p['output_per_million']:g} per million output tokens"
             for p in prices if p["model"] in used]
    return "Prices: " + "; ".join(parts).replace(";", ",") + "." if parts else ""


def stamp(start, ms):
    return (start + timedelta(milliseconds=ms)).isoformat(timespec="milliseconds").replace("+00:00", "Z")


for (case, trace_id, prompt), start in zip(CASES, STARTS):
    t = TRACES[trace_id]
    used = {r["model"] for r in t["runs"] if r["run_type"] == "llm"}
    prices = {p["model"]: (p["input_per_million"], p["output_per_million"]) for p in t["prices"] if p["model"] in used}
    base = datetime.fromisoformat(start).astimezone(timezone.utc)
    runs = [{**{k: v for k, v in r.items() if k not in ("start_ms", "end_ms")},
             "start_time": stamp(base, r["start_ms"]), "end_time": stamp(base, r["end_ms"])} for r in t["runs"]]
    folder = TASK / "use-cases/files" / case
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / "runs.json").write_text(json.dumps(runs, indent=2) + "\n", encoding="utf-8")
    text = prompt.format(prices=price_text(t["prices"], used))
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": text, "verifier": f"verifiers/verifier_{case}.py", "files": {"runs.json": f"use-cases/files/{case}/runs.json"}},
        indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of llm-trace-auditor: the student's {trace_id}, {t["description"]}"""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {prices!r}
EXPECTED = answer("{case}", PRICES)


def check(run):
    return check_answer(run, "{case}", PRICES)
''', encoding="utf-8")
    key = student_audit(t)
    mine = solver.audit(solver.load(case, prices))
    assert all(getattr(key, name) == value for name, value in mine.items()), (case, key, mine)
    print(case, solver.answer(case, prices))


def mistaken(case, prices, mistake):
    t = solver.load(case, prices)
    runs = copy.deepcopy(t["runs"])
    a = solver.audit({"prices": t["prices"], "runs": runs})
    if mistake == "failed calls not counted":
        good = [r for r in runs if r["status"] != "error" or r["run_type"] != "llm"]
        a = solver.audit({"prices": t["prices"], "runs": [r for r in good if r["parent_id"] in {g["id"] for g in good} or r["parent_id"] is None]})
    if mistake == "latency as sum of llm time":
        a["total_latency_ms"] = sum(r["end_ms"] - r["start_ms"] for r in runs if r["run_type"] == "llm")
    if mistake == "critical path by longest child":
        children = {}
        for r in runs:
            children.setdefault(r["parent_id"], []).append(r)
        path = [a["root_run_id"]]
        while children.get(path[-1]):
            path.append(min(children[path[-1]], key=lambda r: (-(r["end_ms"] - r["start_ms"]), r["id"]))["id"])
        a["critical_path"] = path
    if mistake == "depth counts runs":
        a["max_depth"] += 1
    if mistake == "only failed LLM calls listed":
        a["failed_run_ids"] = [r["id"] for r in runs if r["status"] == "error" and r["run_type"] == "llm"]
    if mistake == "one price for every model":
        first = t["prices"][0]
        a["cost_usd"] = round(sum(r["prompt_tokens"] * first["input_per_million"] / 1e6 + r["completion_tokens"] * first["output_per_million"] / 1e6
                                  for r in runs if r["run_type"] == "llm"), 6)
    return [a[k] for k in sorted(a)]


for mistake in ("failed calls not counted", "latency as sum of llm time", "critical path by longest child",
                "depth counts runs", "only failed LLM calls listed", "one price for every model"):
    changed = []
    for case, *_ in CASES:
        prices = importlib.import_module(f"verifier_{case}").PRICES
        if mistaken(case, prices, mistake) != mistaken(case, prices, "none"):
            changed.append(case)
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (TASK / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
