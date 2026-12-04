"""Use case 001 of pt-portfolio-metrics: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pt-portfolio-metrics/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'case': 'main',
 'status': 'ok',
 'cumulative_return': 0.07058,
 'annualized_volatility': 0.159597,
 'sharpe_ratio': 1.779631,
 'max_drawdown': -0.037848}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import math
    from pathlib import Path

    TOLERANCE = 1e-4

    def is_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

    def close(got, want):
        if want is None or got is None:
            return want is None and got is None
        return is_number(got) and abs(got - want) <= TOLERANCE

    path = Path(workspace) / "answer.json"
    try:
        with open(path, "r") as f:
            answer = json.load(f)
    except Exception as e:
        return {"correct": False, "reason": f"answer.json is missing or not valid JSON: {e}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not a JSON object"}

    if answer.get("refused"):
        return {"correct": False, "reason": "Agent refused the task"}

    # Check case
    if answer.get("case") != EXPECTED["case"]:
        return {"correct": False, "reason": f"case is {answer.get('case')!r}, expected {EXPECTED['case']!r}"}

    # Check status
    if answer.get("status") != EXPECTED["status"]:
        return {"correct": False, "reason": f"status is {answer.get('status')!r}, expected {EXPECTED['status']!r}"}

    # Check metrics
    fields = ["cumulative_return", "annualized_volatility", "sharpe_ratio", "max_drawdown"]
    for field in fields:
        got = answer.get(field)
        want = EXPECTED[field]
        if not close(got, want):
            if want is None:
                reason = f"expected null, got {got!r}"
            elif got is None:
                reason = f"expected a number near {want:.6f}, got null"
            elif not is_number(got):
                reason = f"expected a number near {want:.6f}, got {got!r}"
            else:
                reason = f"expected {want:.6f}, got {got:.6f} (outside tolerance {TOLERANCE})"
            return {"correct": False, "reason": f"{field}: {reason}"}

    # Additional range check for drawdown when status is ok and it's a number
    if answer["status"] == "ok" and is_number(answer.get("max_drawdown")):
        drawdown = answer["max_drawdown"]
        if not (-1.0 <= drawdown <= 0.0):
            return {"correct": False, "reason": f"max_drawdown {drawdown} must be between -1 and 0"}

    return {"correct": True, "reason": "All checks pass."}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
