"""Use case 001 of llm-trace-auditor: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/llm-trace-auditor/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'trace_id': 'trace-08-tie',
 'root_run_id': 'run-03',
 'run_count': 5,
 'total_latency_ms': 2003,
 'llm_calls': 2,
 'failed_run_ids': [],
 'prompt_tokens': 1000,
 'completion_tokens': 400,
 'cost_usd': 0.0011,
 'slowest_llm_run_id': 'run-02',
 'critical_path': ['run-03', 'run-01', 'run-02'],
 'max_depth': 2}


def check(workspace):
    import json
    import math
    from pathlib import Path

    trace_id = "trace-08-tie"
    prices = [
        {
            "model": "Qwen/Qwen2.5-Coder-1.5B-Instruct",
            "input_per_million": 0.5,
            "output_per_million": 1.5,
        },
        {
            "model": "Qwen/Qwen2.5-Coder-7B-Instruct",
            "input_per_million": 3.0,
            "output_per_million": 15.0,
        },
    ]
    runs = [
        {
            "id": "run-01",
            "parent_id": "run-03",
            "name": "ExplainA",
            "run_type": "chain",
            "start_ms": 1,
            "end_ms": 2001,
            "status": "success",
            "error": "",
            "model": "",
            "prompt_tokens": 0,
            "completion_tokens": 0,
        },
        {
            "id": "run-02",
            "parent_id": "run-01",
            "name": "ChatHuggingFace",
            "run_type": "llm",
            "start_ms": 2,
            "end_ms": 2001,
            "status": "success",
            "error": "",
            "model": "Qwen/Qwen2.5-Coder-1.5B-Instruct",
            "prompt_tokens": 500,
            "completion_tokens": 200,
        },
        {
            "id": "run-03",
            "parent_id": None,
            "name": "CompareModels",
            "run_type": "chain",
            "start_ms": 0,
            "end_ms": 2003,
            "status": "success",
            "error": "",
            "model": "",
            "prompt_tokens": 0,
            "completion_tokens": 0,
        },
        {
            "id": "run-04",
            "parent_id": "run-05",
            "name": "ChatHuggingFace",
            "run_type": "llm",
            "start_ms": 2,
            "end_ms": 2001,
            "status": "success",
            "error": "",
            "model": "Qwen/Qwen2.5-Coder-1.5B-Instruct",
            "prompt_tokens": 500,
            "completion_tokens": 200,
        },
        {
            "id": "run-05",
            "parent_id": "run-03",
            "name": "ExplainB",
            "run_type": "chain",
            "start_ms": 1,
            "end_ms": 2001,
            "status": "success",
            "error": "",
            "model": "",
            "prompt_tokens": 0,
            "completion_tokens": 0,
        },
    ]

    def expected_audit():
        by_id = {r["id"]: r for r in runs}
        children = {rid: [] for rid in by_id}
        for r in runs:
            pid = r["parent_id"]
            if pid is not None:
                children[pid].append(r)

        root = next(r for r in runs if r["parent_id"] is None)

        depths = {root["id"]: 0}
        stack = [root["id"]]
        while stack:
            rid = stack.pop()
            for child in children[rid]:
                depths[child["id"]] = depths[rid] + 1
                stack.append(child["id"])
        max_depth = max(depths.values())

        critical_path = []
        node = root
        while True:
            critical_path.append(node["id"])
            kids = children[node["id"]]
            if not kids:
                break
            node = max(kids, key=lambda r: (r["end_ms"], -int(r["id"].split("-")[1])))

        price_by_model = {p["model"]: p for p in prices}
        llm_calls = 0
        prompt_tokens = 0
        completion_tokens = 0
        cost = 0.0
        slowest_llm_run_id = None
        slowest_latency = -1

        for r in runs:
            if r["run_type"] == "llm":
                llm_calls += 1
                prompt_tokens += r["prompt_tokens"]
                completion_tokens += r["completion_tokens"]
                price = price_by_model[r["model"]]
                cost += (
                    r["prompt_tokens"] * price["input_per_million"] / 1_000_000
                    + r["completion_tokens"] * price["output_per_million"] / 1_000_000
                )
                latency = r["end_ms"] - r["start_ms"]
                if (
                    slowest_llm_run_id is None
                    or latency > slowest_latency
                    or (latency == slowest_latency and r["id"] < slowest_llm_run_id)
                ):
                    slowest_llm_run_id = r["id"]
                    slowest_latency = latency

        return {
            "trace_id": trace_id,
            "root_run_id": root["id"],
            "run_count": len(runs),
            "total_latency_ms": root["end_ms"] - root["start_ms"],
            "llm_calls": llm_calls,
            "failed_run_ids": sorted(r["id"] for r in runs if r["status"] == "error"),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "cost_usd": round(cost, 6),
            "slowest_llm_run_id": slowest_llm_run_id,
            "critical_path": critical_path,
            "max_depth": max_depth,
        }

    expected = expected_audit()

    path = Path(workspace) / "answer.json"
    if not path.exists():
        return {"correct": False, "reason": "answer.json is missing"}

    try:
        with path.open("r", encoding="utf-8") as f:
            ans = json.load(f)
    except Exception as exc:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {exc}"}

    if not isinstance(ans, dict):
        return {"correct": False, "reason": "answer.json must contain a JSON object"}

    if "refused" in ans:
        return {"correct": False, "reason": "the agent refused the task"}

    missing = [key for key in expected if key not in ans]
    if missing:
        return {
            "correct": False,
            "reason": "missing field(s): " + ", ".join(missing),
        }

    if ans["trace_id"] != trace_id:
        return {
            "correct": False,
            "reason": f"trace_id is {ans['trace_id']!r}, expected {trace_id!r}",
        }

    critical_path = ans.get("critical_path", [])
    if not isinstance(critical_path, list) or not critical_path or critical_path[0] != ans.get("root_run_id"):
        return {"correct": False, "reason": "critical_path must start at root_run_id"}

    failed_run_ids = ans.get("failed_run_ids", [])
    if not isinstance(failed_run_ids, list) or failed_run_ids != sorted(set(failed_run_ids)):
        return {"correct": False, "reason": "failed_run_ids must be unique and sorted"}

    max_depth = ans.get("max_depth", -1)
    if not isinstance(max_depth, (int, float)) or max_depth < len(critical_path) - 1:
        return {"correct": False, "reason": "max_depth is shallower than the critical path"}

    try:
        cost_ok = isinstance(ans["cost_usd"], (int, float)) and math.isfinite(ans["cost_usd"]) and ans["cost_usd"] >= 0
    except Exception:
        cost_ok = False
    if not cost_ok:
        return {"correct": False, "reason": "cost must be a non-negative finite number"}

    for key, want in expected.items():
        if key == "cost_usd":
            got = ans[key]
            if not (
                isinstance(got, (int, float))
                and math.isfinite(got)
                and abs(got - want) <= 0.0000005 + 1e-12
            ):
                return {
                    "correct": False,
                    "reason": f"cost_usd is {got!r}, expected within tolerance of {want!r}",
                }
        elif ans[key] != want:
            return {
                "correct": False,
                "reason": f"{key} is {ans[key]!r}, expected {want!r}",
            }

    return {"correct": True, "reason": "all fields match"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
