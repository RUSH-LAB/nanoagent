"""What every harness-run-comparison verifier checks: the final reply's last <answer> block holds one line per
harness, as SKILL.md states, computed here from the case's runs.json exports."""

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def _round(value, places):
    """A Fraction rounded to places decimals, a half rounding away from zero, as text."""
    exact = Decimal(value.numerator) / Decimal(value.denominator)
    return str(exact.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def summary(case, baseline):
    """EXPECTED: one line per harness in the case's exports, sorted by harness name."""
    cases = {}
    for path in sorted((FILES / case).rglob("runs.json")):
        for run in json.loads(path.read_text(encoding="utf-8"))["runs"]:
            last = {}
            for attempt in run["attempts"]:
                if attempt["case_id"] not in last or attempt["attempt_no"] > last[attempt["case_id"]]["attempt_no"]:
                    last[attempt["case_id"]] = attempt
            cases.setdefault(run["harness"], []).extend(last.values())
    if baseline not in cases:
        raise ValueError(f"case {case}: no harness {baseline!r}")

    def means(attempts):
        scored = [a for a in attempts if a["verdict"] in ("pass", "fail")]
        if not scored:
            return scored, None
        n = len(scored)
        return scored, {key: Fraction(sum(a["metrics"][key] for a in scored), n)
                        for key in ("input_tokens", "output_tokens", "elapsed_ms")}

    _, base = means(cases[baseline])
    lines = []
    for harness in sorted(cases):
        scored, mean = means(cases[harness])
        passed = sum(a["verdict"] == "pass" for a in scored)
        unscored = len(cases[harness]) - len(scored)
        if mean is None:
            lines.append(f"{harness}: passed 0/0, unscored {unscored}, input none, output none, time none s, "
                         f"vs baseline none")
            continue
        change = _round((mean["input_tokens"] - base["input_tokens"]) / base["input_tokens"] * 100, 1)
        change = "0.0" if Decimal(change) == 0 else change
        sign = "+" if Decimal(change) > 0 else ""
        lines.append(f"{harness}: passed {passed}/{len(scored)}, unscored {unscored}, "
                     f"input {_round(mean['input_tokens'], 0)}, output {_round(mean['output_tokens'], 0)}, "
                     f"time {_round(mean['elapsed_ms'] / 1000, 1)} s, vs baseline {sign}{change}%")
    return lines


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer is exactly one expected line per harness, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in lines]
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not the {len(expected)} of {expected!r}"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
