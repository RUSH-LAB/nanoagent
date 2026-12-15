"""The report's numbers, Task 0 tables and figures, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task), failures.tex (every failed run), difficulty.tex,
compare.tex, harnesses.tex, ablation.tex, heldout.tex, main_plot.pdf, tasks_plot.pdf and harnesses_plot.pdf. A run
counts when it is of its task's current code and the benchmark's current version, as in ./run.sh view. Every case of
every task needs at least one such run on every harness and model listed, or the script fails naming the first missing
one. A run that ended in an error (a 429 from the provider, say) is a failure, with its error as the reason.
"""

import csv
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from random import Random
from statistics import mean, median

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    baseline: str = MISSING
    method: str = MISSING
    ablations: list[str] = MISSING
    heldout: list[str] = MISSING
    # The task_code_hash of each task before its cases 006-010 were added: its runs of cases 001-005 still count, since
    # those cases, the skill and the verifiers did not change.
    earlier: list[str] = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    special = {
        "\\": r"\textbackslash{}", "<": r"\textless{}", ">": r"\textgreater{}",
        "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
    }
    return "".join(special.get(c, f"\\{c}" if c in "&%$#_{}" else c) for c in text)


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig) -> tuple[dict[tuple[str, str, str], list[dict]], dict[tuple[str, str, str, str], list[dict]]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one; and every current run
    of the tasks by (task, case, harness, model), for the ablations."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in [*config.tasks, *config.heldout]}
    earlier = dict(entry.split("=", 1) for entry in config.earlier)
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        same = hashes.get(run["task"]) == run["task_code_hash"]
        before = run["task_code_hash"] == earlier.get(run["task"]) and run["case"] <= "005"
        if run["benchmark_version"] == version and (same or before):
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in config.harnesses:
            for model in config.models:
                grouped[task, harness, model] = []
                trials = 3 if harness in (config.baseline, config.method) else 1
                for case in plugins.use_cases(task):
                    key = task, case.id, harness, model
                    made = found.get(key, [])
                    if len(made) < trials:
                        raise SystemExit(f"{task} case {case.id} on {harness} and {model} has {len(made)}/{trials} eligible runs")
                    selected = sorted(
                        made,
                        key=lambda r: (r["run"]["task_code_hash"] == hashes[task], r["run"]["started_at"]),
                        reverse=True,
                    )[:trials]
                    found[key] = selected
                    grouped[task, harness, model].extend(selected)
    return grouped, found


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    return result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]


def write_run_index(grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """Write the exact report cohort with metrics, provenance and full failure reasons."""
    fields = (
        "task", "case", "harness", "model", "benchmark_version", "task_code_hash", "harness_version", "started_at", "platform",
        "correct", "cached_input_tokens", "input_tokens", "output_tokens", "model_calls", "tool_calls", "seconds",
        "cost_usd", "error", "reason",
    )
    with (HERE / "evaluation-runs.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for made in grouped.values():
            for result in made:
                metrics = result["efficiency"]
                writer.writerow({
                    **result["run"],
                    "correct": right(result),
                    "cached_input_tokens": metrics["tokens"]["cached_input"],
                    "input_tokens": metrics["tokens"]["input"],
                    "output_tokens": metrics["tokens"]["output"],
                    "model_calls": metrics["model_calls"],
                    "tool_calls": metrics["tool_calls"],
                    "seconds": metrics["seconds"]["total"],
                    "cost_usd": metrics["cost_usd"],
                    "error": result["result"]["error"],
                    "reason": why(result),
                })


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, and the mean tokens, model calls, seconds and cost per run."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "calls": mean(r["efficiency"]["model_calls"] for r in results),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "cost": mean(r["efficiency"]["cost_usd"] for r in results),
    }


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; for each task and model, the share of all its runs right and each harness's runs right; then \\TaskCount."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            values = {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Cached": f"{s['cached']:,.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Calls": f"{s['calls']:.1f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.4f}"}
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    for task in config.tasks:
        for model in config.models:
            made = [r for harness in config.harnesses for r in grouped[task, harness, model]]
            lines.append(f"\\newcommand{{\\{macro(task, short(model))}Accuracy}}{{{100 * sum(map(right, made)) / len(made):.0f}}}")
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                lines.append(f"\\newcommand{{\\{macro(task, harness, short(model))}Right}}{{{sum(map(right, made))}/{len(made)}}}")
    lines.append(f"\\newcommand{{\\TaskCount}}{{{len(config.tasks)}}}")
    return "\n".join(lines) + "\n"


def failure_kind(result: dict) -> str:
    """A short verifier reason or harness error for the PDF. The CSV keeps the full text."""
    reason = " ".join(why(result).split())
    abbreviated = reason if len(reason) <= 100 else reason[:97] + "..."
    return tex(abbreviated.encode("ascii", "backslashreplace").decode("ascii"))


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right;
    and, apart, every failed run, compactly: per task and model, each harness's failed cases (a case with the same
    reason on several runs is counted, as 003 x3). Returns (task0.tex, failures.tex)."""
    parts, listed = [], []
    for task in config.tasks:
        rows, models = [], []
        for model in config.models:
            harnesses = []
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                failed: dict[tuple[str, str], int] = {}
                for r in made:
                    if not right(r):
                        failed[r["run"]["case"], failure_kind(r)] = failed.get((r["run"]["case"], failure_kind(r)), 0) + 1
                if failed:
                    cases = ", ".join(case + (f"$\\times${n}" if n > 1 else "") + (f" ({kind})" if kind else "") for (case, kind), n in sorted(failed.items()))
                    harnesses.append(f"{tex(harness)} {cases}")
            models.append(f"\\textit{{{tex(short(model))}}}: " + ("; ".join(harnesses) if harnesses else "none"))
        parts += [
            "\\par\\noindent\\begin{minipage}{\\linewidth}",
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\end{minipage}\\par\\medskip\n",
        ]
        listed.append(f"\\paragraph{{{tex(task)}.}} " + ". ".join(models) + ".\n")
    return "\n".join(parts), "\n".join(listed)


def difficulty(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Each task's difficulty as the announcement measures it: Codex's mean tool calls per case on the first model
    (each case's runs averaged first), easy up to 2, medium up to 4 and hard above."""
    rows = ["\\begin{tabular}{lrl}\\toprule", "Task & Tool calls / case & Difficulty \\\\\\midrule"]
    for task in config.tasks:
        cases: dict[str, list[int]] = {}
        for r in grouped[task, "codex", config.models[0]]:
            cases.setdefault(r["run"]["case"], []).append(r["efficiency"]["tool_calls"])
        calls = mean(mean(c) for c in cases.values())
        rows.append(f"{tex(task)} & {calls:.1f} & {'easy' if calls <= 2 else 'medium' if calls <= 4 else 'hard'} \\\\")
    return "\n".join([*rows, "\\bottomrule\\end{tabular}"]) + "\n"


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The share of runs right and the mean input tokens per run, by task, a bar per harness, on the first model."""
    model = config.models[0]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
    width = 0.8 / len(config.harnesses)
    for i, harness in enumerate(config.harnesses):
        xs = [t + (i - (len(config.harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        top.bar(xs, [100 * x["right"] / x["runs"] for x in s], width, label=harness)
        bottom.bar(xs, [x["input"] for x in s], width)
    top.set_ylabel("Runs right (%)")
    bottom.set_ylabel("Input tokens per run")
    bottom.set_xticks(range(len(config.tasks)), config.tasks, rotation=38, ha="right", fontsize=8)
    # Headroom above 100% so the legend does not cover the bars.
    top.set_ylim(0, 122)
    top.set_yticks(range(0, 101, 20))
    top.legend(fontsize=8, ncol=len(config.harnesses), loc="upper center")
    top.set_title(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


def tasks_figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The mean input tokens per run by task, the baseline against the method, a panel per model, in main_plot's colors."""
    fig, axes = plt.subplots(len(config.models), 1, figsize=(7, 5), sharex=True)
    pair = (config.baseline, config.method)
    for ax, model in zip(axes, config.models):
        for i, harness in enumerate(pair):
            xs = [t + (i - 0.5) * 0.4 for t in range(len(config.tasks))]
            ax.bar(xs, [stats(grouped[task, harness, model])["input"] / 1000 for task in config.tasks], 0.4,
                   color=f"C{config.harnesses.index(harness)}", label=harness)
        ax.set_ylabel("Input tokens per run (k)", fontsize=8)
        ax.tick_params(labelsize=8)
        ax.set_title(model, fontsize=9)
    axes[0].legend(fontsize=8)
    axes[-1].set_xticks(range(len(config.tasks)), config.tasks, rotation=38, ha="right", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "tasks_plot.pdf")


def harnesses_figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """Every harness's share of runs right against its mean input tokens and its mean cost per run over all the tasks, a
    column per model, in main_plot's colors."""
    fig, axes = plt.subplots(2, len(config.models), figsize=(7, 5.5))
    for column, model in enumerate(config.models):
        for i, harness in enumerate(config.harnesses):
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            for row, x in enumerate((s["input"] / 1000, 1000 * s["cost"])):
                ax = axes[row][column]
                ax.scatter(x, 100 * s["right"] / s["runs"], color=f"C{i}", s=30)
                ax.annotate(harness, (x, 100 * s["right"] / s["runs"]), xytext=(4, 3), textcoords="offset points", fontsize=8)
        axes[0][column].set_title(model, fontsize=9)
        axes[0][column].set_xlabel("Input tokens per run (k)", fontsize=8)
        axes[1][column].set_xlabel("Cost per run ($ per 1,000 runs)", fontsize=8)
    for ax in axes.flat:
        ax.tick_params(labelsize=8)
        ax.margins(x=0.3, y=0.15)
    for row in axes:
        row[0].set_ylabel("Runs right (%)", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "harnesses_plot.pdf")


def harnesses_table(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Every harness over all the tasks, on each model: its runs right and its mean input tokens, model calls and cost
    per run."""
    rows = [
        "\\begin{tabular}{l" + "rrrr" * len(config.models) + "}\\toprule",
        " & " + " & ".join(f"\\multicolumn{{4}}{{c}}{{{tex(short(model))}}}" for model in config.models) + " \\\\",
        "Harness" + " & Right & Input / run & Calls / run & Cost / run (\\$)" * len(config.models) + " \\\\\\midrule",
    ]
    for harness in config.harnesses:
        cells = []
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            cells += [f"{s['right']}/{s['runs']}", f"{s['input']:,.0f}", f"{s['calls']:.1f}", f"{s['cost']:.4f}"]
        rows.append(f"{tex(harness)} & " + " & ".join(cells) + " \\\\")
    return "\n".join([*rows, "\\bottomrule\\end{tabular}"]) + "\n"


# The per-run measurements the comparison reports. Uncached input is what the provider bills at the full input price.
METRICS = {
    "Input": lambda r: r["efficiency"]["tokens"]["input"],
    "Uncached": lambda r: r["efficiency"]["tokens"]["input"] - r["efficiency"]["tokens"]["cached_input"],
    "Output": lambda r: r["efficiency"]["tokens"]["output"],
    "Calls": lambda r: r["efficiency"]["model_calls"],
    "Cost": lambda r: r["efficiency"]["cost_usd"],
    "Seconds": lambda r: r["efficiency"]["seconds"]["total"],
}
RESAMPLES = 2000


def case_means(made: list[dict]) -> dict[str, dict[str, float]]:
    """Each case's mean of every metric over its runs (its trials), and its share of runs right."""
    cases: dict[str, list[dict]] = {}
    for r in made:
        cases.setdefault(r["run"]["case"], []).append(r)
    return {case: {**{name: mean(map(f, rs)) for name, f in METRICS.items()}, "Right": mean(map(right, rs))} for case, rs in cases.items()}


def change(base: list[dict[str, float]], method: list[dict[str, float]], name: str) -> float:
    """The change of the metric's total over the paired cases, in percent of the baseline's."""
    total = sum(b[name] for b in base)
    return 100 * (sum(m[name] for m in method) - total) / total


def trial(made: list[dict], k: int) -> list[dict]:
    """Each case's k-th run by start time, so one sweep's repeat is compared with the other's."""
    cases: dict[str, list[dict]] = {}
    for r in made:
        cases.setdefault(r["run"]["case"], []).append(r)
    return [sorted(rs, key=lambda r: r["run"]["started_at"])[k] for rs in cases.values()]


def plugin_stats(made: list[dict]) -> tuple[dict[str, tuple[int, int]], int, float]:
    """Each plugin's rewrites of a tool result or schema (events whose text shrank) and the characters they saved, from
    the stats lines Waveform keeps in raw/waveform-base/waveform/; with the Bloom filter's false positives (its exact
    shadow set's count) and the plugins' mean time per run in milliseconds."""
    found: dict[str, tuple[int, int]] = {}
    false_positives, micros = 0, 0
    for r in made:
        folder = next(iter((ROOT / "outputs").glob(f"*--started-at-{r['run']['started_at']}")), None)
        for path in sorted((folder / "raw/waveform-base/waveform").glob("*.jsonl")) if folder else []:
            for line in path.read_text(encoding="utf-8").splitlines():
                event = json.loads(line)
                false_positives += event.get("falsePositives", 0)
                micros += event.get("micros", 0)
                if "chars" in event and "newChars" in event and event["newChars"] < event["chars"]:
                    times, saved = found.get(event["plugin"], (0, 0))
                    found[event["plugin"]] = (times + 1, saved + event["chars"] - event["newChars"])
    return found, false_positives, micros / 1000 / len(made)


def comparison(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """The method against the baseline on each model: the change of each metric's total over the cases (paired by task
    and case, each case's trials averaged first) with a 95% bootstrap interval over cases, the change in each trial on
    its own, and the plugins' stats; with a per-task table of every model. Returns (macros, compare.tex)."""
    rng = Random(480)
    lines = []
    table = [
        "\\begin{tabular}{lcccrrrrrr}\\toprule",
        " & \\multicolumn{2}{c}{Right} & & \\multicolumn{2}{c}{Input / run} & \\multicolumn{2}{c}{Calls / run} & \\multicolumn{2}{c}{Cost / run (\\$)} \\\\",
        f"Task & {tex(config.baseline)} & {tex(config.method)} & $\\Delta$ input & {tex(config.baseline)} & {tex(config.method)} & {tex(config.baseline)} & {tex(config.method)} & {tex(config.baseline)} & {tex(config.method)} \\\\",
    ]
    for model in config.models:
        m = macro(short(model))
        base, method = {}, {}
        for task in config.tasks:
            for case, values in case_means(grouped[task, config.baseline, model]).items():
                base[task, case] = values
            for case, values in case_means(grouped[task, config.method, model]).items():
                method[task, case] = values
        keys = sorted(base)
        b, n = [base[k] for k in keys], [method[k] for k in keys]
        for name in [*METRICS, "Right"]:
            per_run = (lambda xs: 100 * mean(x[name] for x in xs)) if name == "Right" else (lambda xs: mean(x[name] for x in xs))
            form = ".4f" if name == "Cost" else (".1f" if name in ("Seconds", "Calls", "Right") else ",.0f")
            lines += [f"\\newcommand{{\\Cmp{m}{name}Base}}{{{per_run(b):{form}}}}", f"\\newcommand{{\\Cmp{m}{name}Method}}{{{per_run(n):{form}}}}"]
            draws = sorted(change([b[i] for i in idx], [n[i] for i in idx], name) for idx in ([rng.randrange(len(keys)) for _ in keys] for _ in range(RESAMPLES)))
            lines += [
                f"\\newcommand{{\\Cmp{m}{name}Delta}}{{{change(b, n, name):+.1f}}}",
                f"\\newcommand{{\\Cmp{m}{name}Low}}{{{draws[int(0.025 * RESAMPLES)]:+.1f}}}",
                f"\\newcommand{{\\Cmp{m}{name}High}}{{{draws[int(0.975 * RESAMPLES) - 1]:+.1f}}}",
            ]
        lines.append(f"\\newcommand{{\\Cmp{m}Cases}}{{{len(keys)}}}")
        every_base = [r for task in config.tasks for r in grouped[task, config.baseline, model]]
        every_method = [r for task in config.tasks for r in grouped[task, config.method, model]]
        # Runs that answered without a single tool call (from the preloaded skill and files alone), and how many were right.
        for label, made in (("Base", every_base), ("Method", every_method)):
            none = [r for r in made if r["efficiency"]["tool_calls"] == 0]
            lines += [f"\\newcommand{{\\Cmp{m}NoToolRuns{label}}}{{{len(none)}}}", f"\\newcommand{{\\Cmp{m}NoToolRight{label}}}{{{sum(map(right, none))}}}",
                      f"\\newcommand{{\\Cmp{m}Wrong{label}}}{{{len(made) - sum(map(right, made))}}}"]
        # The provider's speed, output tokens per second of generation: latency differences it explains are not the harness's.
        for label, made in (("Base", every_base), ("Method", every_method)):
            speed = sum(r["efficiency"]["tokens"]["output"] for r in made) / sum(r["efficiency"]["seconds"]["generation"] for r in made)
            lines.append(f"\\newcommand{{\\Cmp{m}Speed{label}}}{{{speed:.0f}}}")
        lines += [f"\\newcommand{{\\Cmp{m}RunsBase}}{{{len(every_base)}}}", f"\\newcommand{{\\Cmp{m}RunsMethod}}{{{len(every_method)}}}",
                  f"\\newcommand{{\\Cmp{m}RightBaseRuns}}{{{sum(map(right, every_base))}}}", f"\\newcommand{{\\Cmp{m}RightMethodRuns}}{{{sum(map(right, every_method))}}}"]
        trials = min(len(rs) for task in config.tasks for h in (config.baseline, config.method) for rs in
                     [[r for r in grouped[task, h, model] if r["run"]["case"] == c.id] for c in plugins.use_cases(task)])
        lines.append(f"\\newcommand{{\\Cmp{m}Trials}}{{{DIGITS[trials].lower()}}}")
        for k in range(trials):
            tb = [r for task in config.tasks for r in trial(grouped[task, config.baseline, model], k)]
            tm = [r for task in config.tasks for r in trial(grouped[task, config.method, model], k)]
            for name in ("Input", "Cost", "Calls"):
                total = sum(map(METRICS[name], tb))
                lines.append(f"\\newcommand{{\\Cmp{m}Trial{DIGITS[k + 1]}{name}Delta}}{{{100 * (sum(map(METRICS[name], tm)) - total) / total:+.1f}}}")
            lines.append(f"\\newcommand{{\\Cmp{m}Trial{DIGITS[k + 1]}RightBase}}{{{sum(map(right, tb))}}}")
            lines.append(f"\\newcommand{{\\Cmp{m}Trial{DIGITS[k + 1]}RightMethod}}{{{sum(map(right, tm))}}}")
        found, false_positives, millis = plugin_stats(every_method)
        lines += [f"\\newcommand{{\\Cmp{m}BloomFalsePositives}}{{{false_positives}}}", f"\\newcommand{{\\Cmp{m}PluginMillis}}{{{millis:.0f}}}"]
        for plugin, (times, saved) in found.items():
            lines += [f"\\newcommand{{\\Plugin{macro(plugin)}{m}Times}}{{{times:,}}}", f"\\newcommand{{\\Plugin{macro(plugin)}{m}Chars}}{{{saved:,}}}"]
        table.append(f"\\midrule\\multicolumn{{10}}{{l}}{{\\textit{{{tex(short(model))}}}}} \\\\\\midrule")
        for task in config.tasks:
            tb, tm = grouped[task, config.baseline, model], grouped[task, config.method, model]
            sb, sm = [case_means(tb)[c] for c in sorted(case_means(tb))], [case_means(tm)[c] for c in sorted(case_means(tm))]
            table.append(
                f"{tex(task)} & {sum(map(right, tb))}/{len(tb)} & {sum(map(right, tm))}/{len(tm)} & {change(sb, sm, 'Input'):+.0f}\\% & "
                f"{mean(map(METRICS['Input'], tb)) / 1000:.1f}k & {mean(map(METRICS['Input'], tm)) / 1000:.1f}k & "
                f"{mean(map(METRICS['Calls'], tb)):.1f} & {mean(map(METRICS['Calls'], tm)):.1f} & "
                f"{mean(map(METRICS['Cost'], tb)):.4f} & {mean(map(METRICS['Cost'], tm)):.4f} \\\\"
            )
            t = f"\\Task{macro(task)}{m}"
            lines.append(f"\\newcommand{{{t}InputDelta}}{{{change(sb, sm, 'Input'):+.0f}}}")
            lines.append(f"\\newcommand{{{t}CostDelta}}{{{change(sb, sm, 'Cost'):+.0f}}}")
            lines.append(f"\\newcommand{{{t}Right}}{{{sum(map(right, tb))}/{len(tb)} and {sum(map(right, tm))}/{len(tm)}}}")
            lines.append(f"\\newcommand{{{t}Calls}}{{{mean(map(METRICS['Calls'], tb)):.1f} and {mean(map(METRICS['Calls'], tm)):.1f}}}")
            lines.append(f"\\newcommand{{{t}Input}}{{{mean(map(METRICS['Input'], tb)) / 1000:.1f}k and {mean(map(METRICS['Input'], tm)) / 1000:.1f}k}}")
            # The median and the largest run's input, since one runaway run can move a task's mean.
            lines.append(f"\\newcommand{{{t}Median}}{{{median(map(METRICS['Input'], tb)) / 1000:.1f}k and {median(map(METRICS['Input'], tm)) / 1000:.1f}k}}")
            lines.append(f"\\newcommand{{{t}Max}}{{{max(map(METRICS['Input'], tb)) / 1000:,.0f}k and {max(map(METRICS['Input'], tm)) / 1000:,.0f}k}}")
            none = [r for r in tm if r["efficiency"]["tool_calls"] == 0]
            lines.append(f"\\newcommand{{{t}NoTool}}{{{len(none)}}}")
            lines.append(f"\\newcommand{{{t}NoToolRight}}{{{sum(map(right, none))}}}")
    table.append("\\bottomrule\\end{tabular}")
    return "\n".join(lines) + "\n", "\n".join(table) + "\n"


def stack(made: list[dict]) -> list[str]:
    """The plugins a variant's runs load, in order: the bundles its dsh_patch inserts (waveform/dist/<plugin>.mjs)."""
    stacks = {tuple(re.findall(r"/dist/([a-z-]+)\.mjs", r["given"]["harness"]["dsh_patch"])) for r in made}
    if len(stacks) != 1:
        raise SystemExit(f"the runs of {made[0]['run']['harness']} load different plugins: {sorted(stacks)}")
    return list(stacks.pop())


def ablation(config: ReportConfig, found: dict[tuple[str, str, str, str], list[dict]]) -> tuple[str, str]:
    """Each earlier variant, then the method, against the baseline on the first model, over the cases both ran of those
    the variants ran (each case's trials averaged first), named by the plugins it loads: its trials, runs right and the
    change of the total input, uncached input, model calls and cost; with each row's runs right as a macro, and the
    baseline's over the method's cases. Returns (macros, ablation.tex)."""
    model = config.models[0]
    ablated = {(t, c) for t, c, h, m in found if h in config.ablations and m == model}
    rows, lines = [], []
    for harness in [*config.ablations, config.method]:
        keys = sorted({(t, c) for t, c, h, m in found if h == harness and m == model and (t, c) in ablated and (t, c, config.baseline, m) in found})
        if not keys:
            raise SystemExit(f"outputs/ has no current run of {harness} on {model} paired with {config.baseline}")
        made = [r for k in keys for r in found[*k, harness, model]]
        b = [case_means(found[*k, config.baseline, model])[k[1]] for k in keys]
        n = [case_means(found[*k, harness, model])[k[1]] for k in keys]
        rows.append(f"{' + '.join(map(tex, stack(made)))} & {len(keys)} & {len(made) // len(keys)} & {sum(map(right, made))}/{len(made)} & "
                    + " & ".join(f"{change(b, n, name):+.1f}\\%" for name in ("Input", "Uncached", "Calls", "Cost")) + " \\\\")
        lines.append(f"\\newcommand{{\\Ablation{macro(harness)}Right}}{{{sum(map(right, made))}/{len(made)}}}")
    based = [r for k in keys for r in found[*k, config.baseline, model]]
    lines.append(f"\\newcommand{{\\Ablation{macro(config.baseline)}Right}}{{{sum(map(right, based))}/{len(based)}}}")
    return "\n".join(lines) + "\n", "\n".join([
        "\\begin{center}\\small",
        "\\begin{tabular}{>{\\raggedright\\arraybackslash}p{4.6cm}rrrrrrr}\\toprule",
        "Plugins & Cases & Trials & Right & $\\Delta$ input & $\\Delta$ uncached & $\\Delta$ calls & $\\Delta$ cost \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]) + "\n"


def heldout(config: ReportConfig, found: dict[tuple[str, str, str, str], list[dict]]) -> tuple[str, str]:
    """The held-out tasks, on the first model: a row per task and harness with its runs right and its mean input, model
    calls and cost per run (the baseline and the method needing every case, the others shown for the cases they ran);
    and the method's change of the total input and cost against the baseline over each task's cases. Returns (macros,
    heldout.tex)."""
    model, lines = config.models[0], []
    rows = ["\\begin{tabular}{llrrrr}\\toprule", "Task & Harness & Right & Input / run & Calls / run & Cost / run (\\$) \\\\\\midrule"]
    for task in config.heldout:
        cases = [case.id for case in plugins.use_cases(task)]
        for harness in config.harnesses:
            made = [r for case in cases for r in found.get((task, case, harness, model), [])]
            if not made and harness not in (config.baseline, config.method):
                continue
            if harness in (config.baseline, config.method) and any((task, case, harness, model) not in found for case in cases):
                raise SystemExit(f"outputs/ has no current run of every case of {task} on {harness} and {model}: run it with ./run.sh sweep first")
            s = stats(made)
            rows.append(f"{tex(task)} & {tex(harness)} & {s['right']}/{s['runs']} & {s['input']:,.0f} & {mean(map(METRICS['Calls'], made)):.1f} & {mean(map(METRICS['Cost'], made)):.4f} \\\\")
        b = [case_means(found[task, case, config.baseline, model])[case] for case in cases]
        n = [case_means(found[task, case, config.method, model])[case] for case in cases]
        for name in ("Input", "Cost", "Calls"):
            lines.append(f"\\newcommand{{\\Heldout{macro(task)}{name}Delta}}{{{change(b, n, name):+.0f}}}")
        # The median run's input, which a few runaway runs do not move as they move the mean.
        for label, harness in (("Base", config.baseline), ("Method", config.method)):
            made = [r for case in cases for r in found[task, case, harness, model]]
            lines.append(f"\\newcommand{{\\Heldout{macro(task)}Median{label}}}{{{median(map(METRICS['Input'], made)) / 1000:.0f}k}}")
        rows.append("\\midrule" if task != config.heldout[-1] else "\\bottomrule")
    return "\n".join(lines) + "\n", "\n".join([*rows, "\\end{tabular}"]) + "\n"


def main(config: ReportConfig) -> None:
    grouped, found = runs(config)
    write_run_index(grouped)
    macros, compared = comparison(config, grouped)
    ablation_macros, ablation_table = ablation(config, found)
    macros += ablation_macros
    (HERE / "ablation.tex").write_text(ablation_table, encoding="utf-8")
    held_macros, held_table = heldout(config, found)
    macros += held_macros
    (HERE / "heldout.tex").write_text(held_table, encoding="utf-8")
    (HERE / "numbers.tex").write_text(numbers(config, grouped) + macros, encoding="utf-8")
    tables, failures = task0(config, grouped)
    (HERE / "task0.tex").write_text(tables, encoding="utf-8")
    (HERE / "failures.tex").write_text(failures, encoding="utf-8")
    (HERE / "difficulty.tex").write_text(difficulty(config, grouped), encoding="utf-8")
    (HERE / "compare.tex").write_text(compared, encoding="utf-8")
    (HERE / "harnesses.tex").write_text(harnesses_table(config, grouped), encoding="utf-8")
    figure(config, grouped)
    tasks_figure(config, grouped)
    harnesses_figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, failures.tex, difficulty.tex, compare.tex, harnesses.tex, ablation.tex, heldout.tex, main_plot.pdf, "
          f"tasks_plot.pdf and harnesses_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
