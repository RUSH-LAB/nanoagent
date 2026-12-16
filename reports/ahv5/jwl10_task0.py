"""The Task 0 tables and numbers of jwl10's five tasks, from his summary of his runs.

    uv run --with matplotlib reports/ahv5/jwl10_task0.py

jwl10 ran his tasks on his own machine (benchmark 0.6.2, every case once on each reference harness, on
deepseek/deepseek-v4.1-flash-1017 and openai/gpt-oss-120b), so outputs/ here has no runs of them. jwl10/task0_results.csv
is his summary: one row per task, model and harness, with the runs passed, wrong and errored, the mean cached, input
and output tokens and latency over the 10 cases, and each failure's reason. This script checks that each row's
task_code_hash is the task's current code here, then writes, beside itself, jwl10_task0.tex (one table per task, as
make_numbers.py writes for ahv5's tasks) and jwl10_numbers.tex (a macro for every number the report states about them).
"""

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from make_numbers import failure_list, macro, plugins, short, tex  # noqa: E402

DATA = HERE / "jwl10" / "task0_results.csv"
HARNESSES = ["claude", "codex", "hermes", "pi", "dsh"]
# Codex's mean tool calls per case on deepseek-v4.1-flash-1017, from the pilot table of jwl10's task pull request
# (https://github.com/RUSH-LAB/nanoagent/pull/67); his summary above does not record tool calls.
CODEX_TOOL_CALLS = {"supplier-invoice-match": 4.0, "shipment-export-audit": 4.8, "ticket-recovery": 6.7, "order-migration": 10.2, "ci-repair": 7.4}


def cases(group: str) -> int:
    """How many cases a failure line such as "Cases 001, 007. Output verification. ..." names."""
    return len(re.findall(r"\d{3}", group.split(".", 1)[0]))


def main() -> None:
    with open(DATA, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    tasks = list(dict.fromkeys(r["task"] for r in rows))
    models = list(dict.fromkeys(r["model"] for r in rows))
    for task in tasks:
        here = plugins.task_code_hash(task)
        if {r["task_code_hash"] for r in rows if r["task"] == task} != {here}:
            raise SystemExit(f"{task}: the summary's runs are not of the task's current code ({here})")
    if {r["benchmark_version"] for r in rows} != {plugins.benchmark_version()}:
        raise SystemExit("the summary's runs are not of the benchmark's current version")

    lines, parts = [], []
    for model in models:
        made = [r for r in rows if r["model"] == model]
        runs = sum(int(r["cases"]) for r in made)
        right = sum(int(r["passed"]) for r in made)
        groups = [g for r in made for g in r["failure_details"].splitlines() if g.strip()]
        missing = sum(cases(g) for g in groups if "Missing regular file" in g or "got None" in g)
        values = {"Runs": runs, "Right": right, "Failed": runs - right, "Wrong": sum(int(r["incorrect"]) for r in made),
                  "Errors": sum(int(r["execution_errors"]) for r in made), "NoOutput": missing}
        for harness in HARNESSES:
            h = [r for r in made if r["harness"] == harness]
            values[f"{harness}Accuracy"] = f"{100 * sum(int(r['passed']) for r in h) / sum(int(r['cases']) for r in h):.0f}"
            values[f"{harness}Input"] = f"{sum(float(r['mean_input_tokens']) for r in h) / len(h):,.0f}"
        lines += [f"\\newcommand{{\\{macro('Jwl', short(model), key)}}}{{{value}}}" for key, value in values.items()]
    lines += [f"\\newcommand{{\\{macro(task, 'CodexToolCalls')}}}{{{calls:.1f}}}" for task, calls in CODEX_TOOL_CALLS.items()]
    lines.append(f"\\newcommand{{\\JwlTotalRuns}}{{{sum(int(r['cases']) for r in rows)}}}")

    for task in tasks:
        table, failures = [], []
        for model in models:
            for harness in HARNESSES:
                (r,) = [r for r in rows if r["task"] == task and r["model"] == model and r["harness"] == harness]
                table.append(f"{tex(short(model))} & {tex(harness)} & {float(r['mean_cached_input_tokens']):,.0f} & {float(r['mean_input_tokens']):,.0f} & "
                             f"{float(r['mean_output_tokens']):,.0f} & {r['passed']}/{r['cases']} & {float(r['mean_latency_seconds']):.1f} \\\\")
                for group in filter(str.strip, r["failure_details"].splitlines()):
                    named, reason = group.strip().split(". ", 1)
                    failures += [(model, harness, case, reason) for case in re.findall(r"\d{3}", named)]
        parts += [
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *table,
            "\\bottomrule\\end{tabular}\\end{center}",
            failure_list(failures, HARNESSES),
        ]
    (HERE / "jwl10_numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "jwl10_task0.tex").write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote jwl10_numbers.tex and jwl10_task0.tex in {HERE}")


if __name__ == "__main__":
    main()
