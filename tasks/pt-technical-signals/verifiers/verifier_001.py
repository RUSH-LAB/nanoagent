"""Use case 001 of pt-technical-signals: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pt-technical-signals/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'sma_short': 105.0, 'sma_long': 103.75, 'rsi': 87.5, 'signal': 'buy'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import math
    from pathlib import Path

    def values_equal(actual, expected):
        if type(expected) is float:
            return (
                type(actual) in (int, float)
                and math.isfinite(actual)
                and math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9)
            )
        return type(actual) is type(expected) and actual == expected

    try:
        raw = (Path(workspace) / "answer.json").read_text(encoding="utf-8")
        actual = json.loads(raw)
    except Exception:
        return {"correct": False, "reason": "missing or invalid answer.json"}

    if not isinstance(actual, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in actual:
        return {"correct": False, "reason": "refused"}

    bars = [
        {"date": "2026-01-05", "close": 100.0},
        {"date": "2026-01-06", "close": 102.0},
        {"date": "2026-01-07", "close": 99.0},
        {"date": "2026-01-08", "close": 101.0},
        {"date": "2026-01-09", "close": 104.0},
        {"date": "2026-01-12", "close": 103.0},
        {"date": "2026-01-13", "close": 107.0},
        {"date": "2026-01-14", "close": 50.0},
    ]
    cutoff = "2026-01-13"
    short_window = 2
    long_window = 4
    rsi_period = 3

    eligible = [r["close"] for r in bars if r["date"] <= cutoff]
    sma_short = math.fsum(eligible[-short_window:]) / short_window
    sma_long = math.fsum(eligible[-long_window:]) / long_window

    tail = eligible[-rsi_period - 1:]
    changes = [tail[i] - tail[i - 1] for i in range(1, len(tail))]
    up = math.fsum(d for d in changes if d > 0)
    down = math.fsum(-d for d in changes if d < 0)
    rsi = 50.0 if up + down == 0 else 100.0 * up / (up + down)

    latest = eligible[-1]
    signal = "buy" if latest > sma_short > sma_long else "sell" if latest < sma_short < sma_long else "hold"
    expected = {
        "sma_short": sma_short,
        "sma_long": sma_long,
        "rsi": rsi,
        "signal": signal,
    }

    if actual.keys() != expected.keys():
        return {"correct": False, "reason": "incorrect or incomplete output: wrong keys"}

    bad = [k for k in expected if not values_equal(actual[k], expected[k])]
    if bad:
        return {
            "correct": False,
            "reason": "incorrect or incomplete output: " + ", ".join(f"{k} does not match" for k in bad),
        }

    return {"correct": True, "reason": "matches independent oracle"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
