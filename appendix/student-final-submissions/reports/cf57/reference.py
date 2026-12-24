"""Export the Task 0 matrix separately from the earlier harness comparison."""

import csv
from statistics import mean

from make_analysis import HERE, collect, load_report, right, stats, status, why
from panel_metrics import table as panel_table


def table(config, grouped, tasks):
    lines = [
        "| Model | Harness | Pass | Incorrect | Error | Input | Cached | Output | Calls to tools | Mean s | Median s | USD |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for model in config.models:
        for harness in config.harnesses:
            results = [r for task in tasks for r in grouped[task, harness, model]]
            s = stats(results)
            errors = sum(status(r) == "error" for r in results)
            tools = mean(r["efficiency"]["tool_calls"] for r in results)
            lines.append(
                f"| {model.split('/')[-1]} | {harness} | {s['right']}/{s['runs']} | {s['runs'] - s['right'] - errors} | {errors} | "
                f"{s['input']:,.0f} | {s['cached']:,.0f} | {s['output']:,.0f} | {tools:.1f} | {s['seconds']:.1f} | {s['median_seconds']:.1f} | {s['cost']:.3f} |"
            )
    return lines


def main(config):
    grouped = {
        (task, harness, model): trials[0]
        for (task, model, harness), trials in collect(config, references_only=True).items()
    }
    results = [r for group in grouped.values() for r in group]
    s = stats(results)
    errors = sum(status(r) == "error" for r in results)
    lines = [
        "# Task 0 reference runs",
        "",
        f"Of {s['runs']} runs, {s['right']} passed, {s['runs'] - s['right'] - errors} failed verification and {errors} had execution errors. "
        f"The recorded runs cost ${s['cost']:.2f}, including reused pilots.",
        "",
        "The [case ledger](reference.csv) gives versions, timing, tokens, cost and the first recorded failure reason for each case. "
        "The [task notes](tasks.md) describe the frozen inputs, scoring and prior exposure.",
        "",
        "Tables show mean tokens and tool calls per run, wall time in seconds and total cost in US dollars. Input includes cached tokens. "
        "A pass requires the entire submission to match. Execution errors count in the denominator.",
        "",
        "The matrix reuses 50 DeepSeek Codex pilot results, including the revised open-response pilot. "
        "After a DSH trace decoding failure under Node 24.10.0, the sweep resumed under Node 26.12.1. "
        "It retained 28 completed new runs. The recorded cost excludes 16 attempts that produced no result before the restart.",
        "",
        "Regenerate this report from the repository root with `uv run --with matplotlib reports/cf57/reference.py`.",
        "",
        "## All tasks",
        "",
        *table(config, grouped, config.tasks),
    ]
    for task in config.tasks:
        lines.extend(["", f"## {task}", "", *table(config, grouped, [task])])
    lines.extend([
        "", "## Open-response grades", "",
        "Exact counts matches to the rounded panel mean. Accepted also includes marks backed by at least two evaluators. "
        "Mean absolute error (MAE) and bias use agent minus rounded panel mean in grade points. "
        "These measures cover only complete, valid CSVs. Different coverage limits comparisons. "
        "Time and total input plus output tokens are divided by all assigned responses, including failed attempts.",
        "", *panel_table(),
    ])
    with (HERE / "reference.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["task", "case", "task_hash", "benchmark_version", "model", "harness", "harness_version", "started_at", "status",
                         "input", "cached_input", "output", "tool_calls", "seconds", "cost_usd", "failure_reason"])
        for r in results:
            run, usage = r["run"], r["efficiency"]
            writer.writerow([
                run["task"], run["case"], run["task_code_hash"], run["benchmark_version"], run["model"], run["harness"], run["harness_version"], run["started_at"],
                status(r), usage["tokens"]["input"], usage["tokens"]["cached_input"], usage["tokens"]["output"], usage["tool_calls"],
                usage["seconds"]["total"], usage["cost_usd"], "" if right(r) else why(r),
            ])
    (HERE / "reference.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(load_report())
