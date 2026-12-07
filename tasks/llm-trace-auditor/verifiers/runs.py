"""What every llm-trace-auditor verifier checks: the final reply's last <answer> block holds the eleven "Name: value"
lines of SKILL.md's output format. The audit is the student's (submissions/llm-trace-auditor/src/plugin/audit.py,
audit), run on the case's runs.json, its ISO times read as milliseconds, with the prices the message states."""

import json
import re
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
COST_TOLERANCE = 0.0000005  # the student's checks.COST_TOLERANCE


def audit(t):
    """The student's audit, unchanged but for returning a dict instead of the contract's AuditOutput."""
    runs = {r["id"]: r for r in t["runs"]}
    [root] = [r for r in runs.values() if r["parent_id"] is None]
    children = {}
    for r in runs.values():
        if r["parent_id"] is not None:
            children.setdefault(r["parent_id"], []).append(r)
    prices = {p["model"]: p for p in t["prices"]}
    llm = [r for r in runs.values() if r["run_type"] == "llm"]
    # Exact, in fractions of a dollar, so that a cost ending in a 5 at the seventh decimal rounds up, as SKILL.md says
    # (the student's float sum and round() could round such a half down).
    cost = sum(
        r["prompt_tokens"] * Fraction(str(prices[r["model"]]["input_per_million"])) / 10**6
        + r["completion_tokens"] * Fraction(str(prices[r["model"]]["output_per_million"])) / 10**6
        for r in llm
    )
    slowest = min(llm, key=lambda r: (-(r["end_ms"] - r["start_ms"]), r["id"]))["id"] if llm else ""

    path, node = [root["id"]], root
    while children.get(node["id"]):
        node = min(children[node["id"]], key=lambda r: (-r["end_ms"], r["id"]))
        path.append(node["id"])

    def depth(r):
        return 0 if r["parent_id"] is None else 1 + depth(runs[r["parent_id"]])

    return dict(
        root_run_id=root["id"],
        run_count=len(runs),
        total_latency_ms=root["end_ms"] - root["start_ms"],
        llm_calls=len(llm),
        failed_run_ids=sorted(r["id"] for r in runs.values() if r["status"] == "error"),
        prompt_tokens=sum(r["prompt_tokens"] for r in llm),
        completion_tokens=sum(r["completion_tokens"] for r in llm),
        cost_usd=(Decimal(cost.numerator) / Decimal(cost.denominator)).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP),
        slowest_llm_run_id=slowest,
        critical_path=path,
        max_depth=max(depth(r) for r in runs.values()),
    )


def millis(text):
    return round(datetime.fromisoformat(text).timestamp() * 1000)


def load(case, prices):
    """The case's runs.json as the student's trace: times in milliseconds, prices from the message."""
    runs = json.loads((FILES / case / "runs.json").read_text(encoding="utf-8"))
    return {"prices": [{"model": model, "input_per_million": price[0], "output_per_million": price[1]}
                       for model, price in prices.items()],
            "runs": [{**{k: v for k, v in run.items() if k not in ("start_time", "end_time")},
                      "start_ms": millis(run["start_time"]), "end_ms": millis(run["end_time"])} for run in runs]}


def answer(case, prices):
    """EXPECTED: the eleven lines of the output format."""
    a = audit(load(case, prices))
    return [f"Root: {a['root_run_id']}", f"Runs: {a['run_count']}", f"Latency ms: {a['total_latency_ms']}",
            f"LLM calls: {a['llm_calls']}", f"Failed: {', '.join(a['failed_run_ids']) or 'none'}",
            f"Prompt tokens: {a['prompt_tokens']}", f"Completion tokens: {a['completion_tokens']}",
            f"Cost: {a['cost_usd']:.6f}", f"Slowest LLM call: {a['slowest_llm_run_id'] or 'none'}",
            f"Critical path: {', '.join(a['critical_path'])}", f"Max depth: {a['max_depth']}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, case, prices):
    """Whether each of the eleven lines is right, in order; the cost within the student's 0.0000005 USD."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(case, prices)
    got = [" ".join(line.split()) for line in lines]
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not the {len(want)} of {want!r}"}
    for line, right in zip(got, want):
        if right.startswith("Cost: ") and line.startswith("Cost: "):
            try:
                if abs(float(line[6:]) - float(right[6:])) <= COST_TOLERANCE + 1e-12:
                    continue
            except ValueError:
                pass
        if line != right:
            return {"correct": False, "reason": f"{line!r} is wrong: it should be {right!r}"}
    return {"correct": True, "reason": f"the answer is {want!r}"}
