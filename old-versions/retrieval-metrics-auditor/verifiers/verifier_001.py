"""Use case 001 of retrieval-metrics-auditor: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/retrieval-metrics-auditor/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'run_id': 'run-01-lsh-ast-t03',
 'queries_total': 15,
 'queries_evaluated': 12,
 'recall_at_k': 0.9375,
 'precision_at_k': 0.5,
 'mrr': 1.0,
 'hit_rate': 1.0,
 'empty_rate': 0.1333,
 'latency_p50_ms': 0.22,
 'latency_p95_ms': 1.0}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import math
    from pathlib import Path

    try:
        with (Path(workspace) / "answer.json").open(encoding="utf-8-sig") as f:
            answer = json.load(f)
    except Exception as exc:
        return {"correct": False, "reason": f"answer.json is missing or invalid JSON: {exc}"}

    if not isinstance(answer, dict) or "refused" in answer:
        return {"correct": False, "reason": "answer.json must be a JSON object without a refused key"}

    expected = EXPECTED
    exact_fields = ("run_id", "queries_total", "queries_evaluated")
    rate_fields = ("recall_at_k", "precision_at_k", "mrr", "hit_rate", "empty_rate")
    latency_fields = ("latency_p50_ms", "latency_p95_ms")
    rate_tolerance = 0.0005
    latency_tolerance = 0.005

    def is_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    for field in exact_fields:
        if field not in answer:
            return {"correct": False, "reason": f"missing {field!r}"}
        if field == "run_id":
            if not isinstance(answer[field], str) or answer[field] != expected[field]:
                return {"correct": False, "reason": f"run_id is {answer[field]!r}, expected {expected[field]!r}"}
        elif not is_number(answer[field]) or answer[field] != expected[field]:
            return {"correct": False, "reason": f"{field} is {answer[field]!r}, expected {expected[field]!r}"}

    for field in rate_fields + latency_fields:
        if field not in answer:
            return {"correct": False, "reason": f"missing {field!r}"}
        got = answer[field]
        want = expected[field]
        tolerance = rate_tolerance if field in rate_fields else latency_tolerance
        if not is_number(got) or not math.isfinite(got) or not is_number(want) or abs(got - want) > tolerance + 1e-12:
            return {"correct": False, "reason": f"{field} is {got!r}, expected {want!r} within {tolerance}"}

    return {"correct": True, "reason": "all metrics match"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
