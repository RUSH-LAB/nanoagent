"""Use case 001 of pt-trade-replay: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pt-trade-replay/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'case': 'main',
 'status': 'ok',
 'positions': {'AAA': 70, 'DDD': 10},
 'cash': 14942.0,
 'realized_pnl': 2250.0,
 'total_fees': 8.0,
 'turnover': 1.7775,
 'hhi': 0.5284004129212975,
 'cash_exposure': 0.6473442509314618,
 'rejected_trade_ids': ['t5', 't6']}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    def close(got, want, tol):
        if want is None:
            return got is None
        return isinstance(got, (int, float)) and not isinstance(got, bool) and abs(got - want) <= tol

    MONEY_TOL = 0.005
    RATIO_TOL = 0.0005

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "missing answer.json"}
    try:
        with open(answer_path) as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer is not a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "agent refused to answer"}

    expected = EXPECTED  # use the module-level expected

    # Compare case
    if answer.get("case") != expected["case"]:
        return {"correct": False, "reason": f"case mismatch: got {answer.get('case')!r}, expected {expected['case']!r}"}

    # Compare status
    if answer.get("status") != expected["status"]:
        return {"correct": False, "reason": f"status mismatch: got {answer.get('status')!r}, expected {expected['status']!r}"}

    # Compare positions (exact dict)
    if answer.get("positions") != expected["positions"]:
        return {"correct": False, "reason": f"positions mismatch: got {answer.get('positions')!r}, expected {expected['positions']!r}"}

    # Compare rejected_trade_ids: sorted equal and no duplicates
    got_rejected = answer.get("rejected_trade_ids", [])
    if not isinstance(got_rejected, list) or sorted(got_rejected) != sorted(expected["rejected_trade_ids"]) or len(set(got_rejected)) != len(got_rejected):
        return {"correct": False, "reason": f"rejected_trade_ids mismatch: got {got_rejected!r}, expected {expected['rejected_trade_ids']!r}"}

    # Compare numeric fields with tolerances
    for field, tol in [
        ("cash", MONEY_TOL),
        ("realized_pnl", MONEY_TOL),
        ("total_fees", MONEY_TOL),
        ("turnover", RATIO_TOL),
        ("hhi", RATIO_TOL),
        ("cash_exposure", RATIO_TOL),
    ]:
        got = answer.get(field)
        want = expected[field]
        if not close(got, want, tol):
            return {"correct": False, "reason": f"{field} mismatch: got {got!r}, expected {want!r}"}

    return {"correct": True, "reason": "correct"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
