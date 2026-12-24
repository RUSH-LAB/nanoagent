"""The report's numbers, tables and figures, from the current runs in outputs/.

    uv run --with matplotlib reports/tc82/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task), comparison.tex (the method against its baseline, over
all tasks and per task), stability.tex (each repeat on its own), main_plot.pdf, comparison_plot.pdf and tools_plot.pdf,
and prints the comparison. A run counts when it is of its task's current code and the benchmark's current version, as
in ./run.sh view. Every case of every task needs at least one such run on every harness and model listed, or the script
fails naming the first missing one. A run that ended in an error (a 429 from the provider, say) is a failure, with its
error as the reason. The comparison is on the first model.
"""

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import accumulate
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
# Categorical slots 1 and 2 of the dataviz skill's validated light palette, one per harness in report.yaml's order.
HARNESS_COLORS = ["#257de0", "#f47230"]
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
# The comparison's measures: macro key, label, stats key, format, and whether its change is in points (else percent).
MEASURES = [
    ("Pass", "Pass rate (%)", "pass", "{:.1f}", True),
    ("ToolCalls", "Tool calls", "tool_calls", "{:.2f}", False),
    ("Input", "Input tokens", "input", "{:,.0f}", False),
    ("Output", "Output tokens", "output", "{:,.0f}", False),
    ("CostPerRun", "Cost per run (USD)", "cost_run", "{:.4f}", False),
    ("Seconds", "Latency (s)", "seconds", "{:.1f}", False),
]


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    baseline: str = MISSING
    method: str = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one. Each result keeps its
    run folder as "folder"."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result | {"folder": path.parent})
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in config.harnesses:
            for model in config.models:
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    if not (made := found.get((task, case.id, harness, model))):
                        raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                    grouped[task, harness, model] += made
    return grouped


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    return result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right and their share, mean tool calls, tokens, cost and seconds per run, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "pass": 100 * sum(map(right, results)) / len(results),
        "tool_calls": mean(r["efficiency"]["tool_calls"] for r in results),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "cost_run": mean(r["efficiency"]["cost_usd"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def change(base: float, method: float, points: bool) -> float:
    """The method's change from the baseline: in points for a share, else in percent of the baseline."""
    return method - base if points else 100 * (method - base) / base


def signed(value: float) -> str:
    return f"{value:+.1f}".replace("-", "$-$")


def repeats(results: list[dict]) -> dict[int, list[dict]]:
    """The runs by repeat: each case's runs in the order they started, the first of every case being repeat 1."""
    by_case: dict[tuple[str, str], list[dict]] = {}
    for r in sorted(results, key=lambda r: r["run"]["started_at"]):
        by_case.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r)
    made: dict[int, list[dict]] = {}
    for made_for_case in by_case.values():
        for number, r in enumerate(made_for_case, 1):
            made.setdefault(number, []).append(r)
    return made


def tool_use(result: dict) -> Counter:
    """A run's tool calls by tool name, with shell calls that name /tmp and fail counted apart as "failed on /tmp", and
    beside them "tool_search sharing a model call": its tool_search calls made with another tool call in one model call."""
    entries = json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    exits = {e["tool_call_id"]: e.get("exit_code") for e in entries if e["type"] == "tool_result"}
    calls = [e for e in entries if e["type"] == "assistant_tool_call"]
    per_model_call = Counter(e["model_call"] for e in calls)
    used = Counter()
    for e in calls:
        failed_tmp = "/tmp" in json.dumps(e["content"]["arguments"]) and exits.get(e["tool_call_id"]) not in (0, None)
        used["failed on /tmp" if failed_tmp else e["content"]["name"]] += 1
        used["tool_search sharing a model call"] += e["content"]["name"] == "tool_search" and per_model_call[e["model_call"]] > 1
    return used


def unfinished(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> list[Path]:
    """Run folders of the compared tasks, harness versions and model that hold no result.json: runs the benchmark could
    not record, which ./run.sh view does not count and the sweep made again."""
    folders = []
    for (task, harness, model), made in grouped.items():
        run = made[0]["run"]
        prefix = f"task-{task}--task-code-hash-{run['task_code_hash']}--benchmark-version-{run['benchmark_version']}--case-"
        middle = f"--harness-{harness}--harness-version-{run['harness_version']}--model-{model.replace('/', '_')}--"
        folders += [f for f in (ROOT / "outputs").glob(prefix + "*") if middle in f.name and not (f / "result.json").exists()]
    return sorted(folders)


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; then \\TotalRuns and \\TotalCost of every run counted; then the comparison's (comparison_numbers)."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            values = {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{s['pass']:.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}"}
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    return "\n".join(lines + comparison_numbers(config, grouped)) + "\n"


def scopes(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], harness: str) -> dict[str, list[dict]]:
    """The harness's runs on the first model: over all tasks ("All"), then task by task."""
    model = config.models[0]
    return {"All": [r for task in config.tasks for r in grouped[task, harness, model]]} | {task: grouped[task, harness, model] for task in config.tasks}


def comparison_numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> list[str]:
    """Macros of the comparison on the first model, each named by its scope (All or a task), its role (Base, Method or
    Change) and its measure, e.g. \\AllChangeInput; then per-case wins, tool use per run, failures and unrecorded runs."""
    base, method = scopes(config, grouped, config.baseline), scopes(config, grouped, config.method)
    spans = []
    for r in base["All"] + method["All"]:
        start = datetime.strptime(r["run"]["started_at"], "%Y%m%dT%H%M%S%f")
        spans += [(start, 1), (start + timedelta(seconds=r["efficiency"]["seconds"]["total"]), -1)]
    lines = [
        f"\\newcommand{{\\Tasks}}{{{len(config.tasks)}}}",
        f"\\newcommand{{\\CasesPerTask}}{{{'/'.join(sorted({str(len(plugins.use_cases(task))) for task in config.tasks}))}}}",
        f"\\newcommand{{\\Repeats}}{{{'/'.join(sorted({str(max(repeats(made))) for made in (base['All'], method['All'])}))}}}",
        f"\\newcommand{{\\BaseVersion}}{{{base['All'][0]['run']['harness_version']}}}",
        f"\\newcommand{{\\MethodVersion}}{{{method['All'][0]['run']['harness_version']}}}",
        f"\\newcommand{{\\PeakConcurrent}}{{{max(accumulate(step for _, step in sorted(spans)))}}}",
    ]
    for scope in base:
        b, m = stats(base[scope]), stats(method[scope])
        lines += [f"\\newcommand{{\\{macro(scope, 'Runs')}}}{{{b['runs']}}}"]
        lines += [f"\\newcommand{{\\{macro(scope, 'Base', 'Right')}}}{{{b['right']}}}", f"\\newcommand{{\\{macro(scope, 'Method', 'Right')}}}{{{m['right']}}}"]
        for key, _, field, form, points in MEASURES:
            lines += [f"\\newcommand{{\\{macro(scope, 'Base', key)}}}{{{form.format(b[field])}}}",
                      f"\\newcommand{{\\{macro(scope, 'Method', key)}}}{{{form.format(m[field])}}}",
                      f"\\newcommand{{\\{macro(scope, 'Change', key)}}}{{{signed(change(b[field], m[field], points))}}}"]
    # Cases where the method's mean over its repeats is below the baseline's.
    by_case: dict[tuple[str, str, str], list[dict]] = {}
    for role, made in (("Base", base["All"]), ("Method", method["All"])):
        for r in made:
            by_case.setdefault((role, r["run"]["task"], r["run"]["case"]), []).append(r)
    cases = sorted({(task, case) for _, task, case in by_case})
    lines.append(f"\\newcommand{{\\Cases}}{{{len(cases)}}}")
    for key, _, field, _, _ in MEASURES[1:]:
        lower = sum(stats(by_case["Method", *c])[field] < stats(by_case["Base", *c])[field] for c in cases)
        lines.append(f"\\newcommand{{\\{macro('Cases', 'Lower', key)}}}{{{lower}}}")
    # Latency of the runs that started while both harnesses were running, from the later first start to the earlier last.
    starts = [[r["run"]["started_at"] for r in made] for made in (base["All"], method["All"])]
    first, last = max(min(s) for s in starts), min(max(s) for s in starts)
    for role, made in (("Base", base["All"]), ("Method", method["All"])):
        shared = [r for r in made if first <= r["run"]["started_at"] <= last]
        lines.append(f"\\newcommand{{\\{macro(role, 'Shared', 'Runs')}}}{{{len(shared)}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'Shared', 'Seconds')}}}{{{stats(shared)['seconds']:.1f}}}")
        used = [tool_use(r) for r in made]
        total = sum(used, Counter())
        for name in sorted(total):
            lines.append(f"\\newcommand{{\\{macro(role, name, 'PerRun')}}}{{{total[name] / len(made):.2f}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'RunsFailedOnTmp')}}}{{{sum(u['failed on /tmp'] > 0 for u in used)}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'FailedOnTmp')}}}{{{total['failed on /tmp']}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'RunsUsing', 'inspect_workspace')}}}{{{sum(u['inspect_workspace'] > 0 for u in used)}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'SearchesSharingAModelCall')}}}{{{total['tool_search sharing a model call']}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'Searches')}}}{{{total['tool_search']}}}")
        lines.append(f"\\newcommand{{\\{macro(role, 'Failures')}}}{{{sum(not right(r) for r in made)}}}")
    lines.append(f"\\newcommand{{\\Unrecorded}}{{{len(unfinished(config, grouped))}}}")
    return lines


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then every failed run with the verifier's reason or the harness's error."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for model in config.models:
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                failures += [f"{tex(short(model))}, {tex(harness)}, case {r['run']['case']}: {tex(why(r))}" for r in made if not right(r)]
        parts += [
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\noindent Failures: " + ("; ".join(failures) if failures else "none") + ".\n",
        ]
    return "\n".join(parts)


def comparison(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """The comparison table, over all tasks and then task by task: each measure on the baseline and the method and the
    change; as LaTeX, and as plain text to print."""
    base, method = scopes(config, grouped, config.baseline), scopes(config, grouped, config.method)
    rows, text = [], []
    head = f"{'Scope':<28} {'Measure':<19} {config.baseline:>12} {config.method:>12} {'Change':>9}"
    text += [f"{config.baseline} vs {config.method} on {config.models[0]}", head, "-" * len(head)]
    for scope in base:
        b, m = stats(base[scope]), stats(method[scope])
        label = f"All {len(config.tasks)} tasks" if scope == "All" else scope
        rows.append(f"\\multicolumn{{4}}{{l}}{{\\textbf{{{tex(label)}}} ({b['runs']} + {m['runs']} runs)}} \\\\")
        for _, name, field, form, points in MEASURES:
            delta = change(b[field], m[field], points)
            unit = " pp" if points else "%"
            rows.append(f"\\quad {tex(name)} & {form.format(b[field])} & {form.format(m[field])} & {signed(delta)}{tex(unit)} \\\\")
            text.append(f"{label:<28} {name:<19} {form.format(b[field]):>12} {form.format(m[field]):>12} {delta:>+7.1f}{unit:<3}")
        rows.append("\\addlinespace")
        text.append("")
    table = [
        "\\begin{tabular}{lrrr}\\toprule",
        f"Measure (mean per run) & {tex(config.baseline)} & {tex(config.method)} & Change \\\\\\midrule",
        *rows[:-1],
        "\\bottomrule\\end{tabular}",
    ]
    return "\n".join(table) + "\n", "\n".join(text)


def stability(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One row per harness and repeat over all tasks on the first model: each measure over that repeat's runs."""
    rows = []
    for harness in (config.baseline, config.method):
        for number, made in repeats(scopes(config, grouped, harness)["All"]).items():
            s = stats(made)
            rows.append(f"{tex(harness)} & {number} & {s['right']}/{s['runs']} & " + " & ".join(form.format(s[field]) for _, _, field, form, _ in MEASURES[1:]) + " \\\\")
        rows.append("\\addlinespace")
    return "\n".join([
        "\\begin{tabular}{lcc" + "r" * (len(MEASURES) - 1) + "}\\toprule",
        "Harness & Repeat & Right & " + " & ".join(tex(name) for _, name, _, _, _ in MEASURES[1:]) + " \\\\\\midrule",
        *rows[:-1],
        "\\bottomrule\\end{tabular}",
    ]) + "\n"


def styled(ax) -> None:
    """Recessive axes: no box but the baseline, a light horizontal grid behind the marks, muted tick labels."""
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}" if value >= 1000 else f"{value:g}"))


def task_labels(tasks: list[str]) -> list[str]:
    """The task names without the prefix they all share, such as a NetID."""
    first = tasks[0].split("-")[0] + "-"
    return [task.removeprefix(first) for task in tasks] if all(task.startswith(first) for task in tasks) else tasks


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The share of runs right and the mean input tokens per run, by task, a bar per harness, on the first model."""
    model = config.models[0]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
    width = 0.8 / len(config.harnesses)
    for i, harness in enumerate(config.harnesses):
        xs = [t + (i - (len(config.harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        top.bar(xs, [x["pass"] for x in s], width * 0.92, label=harness, color=HARNESS_COLORS[i])
        bottom.bar(xs, [x["input"] for x in s], width * 0.92, color=HARNESS_COLORS[i])
    for ax in (top, bottom):
        styled(ax)
    top.set_ylabel("Runs right (%)", color=TEXT, fontsize=9)
    bottom.set_ylabel("Input tokens per run", color=TEXT, fontsize=9)
    bottom.set_xticks(range(len(config.tasks)), task_labels(config.tasks), rotation=20, ha="right", fontsize=8)
    fig.legend(*top.get_legend_handles_labels(), fontsize=8, ncol=len(config.harnesses), frameon=False, loc="upper right")
    fig.suptitle(model, fontsize=9, color=TEXT, x=0.08, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(HERE / "main_plot.pdf")
    plt.close(fig)


def comparison_figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """Small multiples, one per measure: by task, a bar per harness for its mean over every run, and a whisker from the
    lowest to the highest of its repeats' means."""
    model = config.models[0]
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), sharex=True)
    width = 0.38
    for ax, (_, name, field, _, _) in zip(axes.flat, MEASURES):
        for i, harness in enumerate((config.baseline, config.method)):
            xs = [t + (i - 0.5) * width for t in range(len(config.tasks))]
            whole = [stats(grouped[task, harness, model])[field] for task in config.tasks]
            each = [[stats(made)[field] for made in repeats(grouped[task, harness, model]).values()] for task in config.tasks]
            low = [w - min(e) for w, e in zip(whole, each)]
            high = [max(e) - w for w, e in zip(whole, each)]
            ax.bar(xs, whole, width * 0.92, color=HARNESS_COLORS[config.harnesses.index(harness)], label=harness)
            ax.errorbar(xs, whole, yerr=[low, high], fmt="none", ecolor=TEXT, elinewidth=0.8, capsize=2)
        styled(ax)
        ax.set_title(name, fontsize=9, color=TEXT, loc="left")
    for ax in axes[1]:
        ax.set_xticks(range(len(config.tasks)), task_labels(config.tasks), rotation=30, ha="right", fontsize=8)
    fig.legend(*axes[0][0].get_legend_handles_labels(), fontsize=8, ncol=2, frameon=False, loc="upper right")
    fig.suptitle(f"Mean per run by task on {model}; whiskers span the repeats' means", fontsize=9, color=MUTED, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(HERE / "comparison_plot.pdf")
    plt.close(fig)


def tools_figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """Mean tool calls per run by kind, a stacked bar per task and harness on the first model."""
    model = config.models[0]
    kinds = [("other shell calls", "#b3b3b3"), ("failed on /tmp", "#ee7fac"), ("tool_search", "#00b894"), ("inspect_workspace", "#f2a600")]
    bars, labels = [], []
    for task, label in zip(config.tasks, task_labels(config.tasks)):
        for harness in (config.baseline, config.method):
            made = grouped[task, harness, model]
            used = sum((tool_use(r) for r in made), Counter())
            shell = used["exec_command"] + used["write_stdin"]
            bars.append([n / len(made) for n in (shell, used["failed on /tmp"], used["tool_search"], used["inspect_workspace"])])
            labels.append(f"{label}  {harness}")
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ys = [i + i // 2 * 0.6 for i in range(len(bars))][::-1]
    left = [0.0] * len(bars)
    for k, (kind, color) in enumerate(kinds):
        values = [bar[k] for bar in bars]
        ax.barh(ys, values, 0.8, left=left, color=color, label=kind, edgecolor="white", linewidth=1)
        left = [a + b for a, b in zip(left, values)]
    for y, total in zip(ys, left):
        ax.text(total + 0.1, y, f"{total:.1f}", va="center", fontsize=7, color=TEXT)
    ax.set_yticks(ys, labels, fontsize=7)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=7, length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Tool calls per run", fontsize=8, color=TEXT)
    ax.legend(fontsize=7, ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(0.4, 1.0))
    fig.tight_layout()
    fig.savefig(HERE / "tools_plot.pdf")
    plt.close(fig)


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    table, text = comparison(config, grouped)
    (HERE / "comparison.tex").write_text(table, encoding="utf-8")
    (HERE / "stability.tex").write_text(stability(config, grouped), encoding="utf-8")
    figure(config, grouped)
    comparison_figure(config, grouped)
    tools_figure(config, grouped)
    print(text)
    print(f"wrote numbers.tex, task0.tex, comparison.tex, stability.tex, main_plot.pdf, comparison_plot.pdf and tools_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
