"""The report's numbers, Task 0 tables, comparison table and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task), compare.tex (each compared harness per task) and
main_plot.pdf. Added for this report (as620, yh207): `comparisons`, pairs of a baseline and a variant, each compared case
by case (paired bootstrap, `bootstrap` resamples, seed 0), and the tool calls each harness spends looking at files. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import json
import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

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
    # Pairs [baseline, variant] compared case by case (Sections 5 and 8).
    comparisons: list[list[str]] = MISSING
    bootstrap: int = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            result["_dir"] = path.parent
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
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
    """Runs, runs right, mean tokens and seconds per run, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; then \\TotalRuns and \\TotalCost of every run counted."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            values = {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}"}
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    return "\n".join(lines) + "\n"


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
    bottom.set_xticks(range(len(config.tasks)), config.tasks, rotation=20, ha="right", fontsize=8)
    top.legend(fontsize=8, ncol=len(config.harnesses))
    top.set_title(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


METRICS = {  # macro word: what a run measures
    "Calls": lambda r: r["efficiency"]["model_calls"],
    "Tools": lambda r: r["efficiency"]["tool_calls"],
    "Input": lambda r: r["efficiency"]["tokens"]["input"],
    "Output": lambda r: r["efficiency"]["tokens"]["output"],
    "Seconds": lambda r: r["efficiency"]["seconds"]["total"],
    "Cost": lambda r: r["efficiency"]["cost_usd"],
    "Right": lambda r: 100 * right(r),
}
SHOWN = {"Calls": "{:.2f}", "Tools": "{:.2f}", "Input": "{:,.0f}", "Output": "{:,.0f}", "Seconds": "{:.2f}", "Cost": "{:.5f}", "Right": "{:.1f}"}
INSPECT = re.compile(r"\b(cat|head|tail|wc|ls|sed -n|file)\b")
CODE = re.compile(r"python3? (-c|<<|[\w/.-]+\.py)|sqlite3 .*select", re.I)


def calls_of(result: dict) -> list[str]:
    entries = json.loads((result["_dir"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    return [json.dumps(e["content"]) for e in entries if e["type"] == "assistant_tool_call"]


def looks(call: str) -> bool:
    """A tool call that only looks at files: a shell command such as cat, head or ls that runs no code."""
    lowered = call.lower()
    return "SKILL.md" not in call and "profile_files" not in call and bool(INSPECT.search(lowered)) and not CODE.search(lowered)


def comparison(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[list[str], str]:
    """Macros and compare.tex: per harness in a comparison its mean per run of each metric, the calls that only look at
    files, and runs that never read the skill; per pair the mean over cases of the per-case difference (variant minus
    baseline, each case's runs averaged first), its percent of the baseline and a 95% paired bootstrap interval."""
    model = config.models[0]
    lines, names = [], list(dict.fromkeys(h for pair in config.comparisons for h in pair))
    for harness in names:
        made = [r for task in config.tasks for r in grouped[task, harness, model]]
        calls = [calls_of(r) for r in made]
        name = macro(harness)
        lines += [f"\\newcommand{{\\{name}Mean{key}}}{{{SHOWN[key].format(mean(f(r) for r in made))}}}" for key, f in METRICS.items()]
        lines += [f"\\newcommand{{\\{name}LookCalls}}{{{mean(sum(map(looks, c)) for c in calls):.2f}}}",
                  f"\\newcommand{{\\{name}NoSkillRuns}}{{{sum(not any('SKILL.md' in x for x in c) for c in calls)}}}",
                  f"\\newcommand{{\\{name}ProfileRuns}}{{{sum(any('profile_files' in x for x in c) for c in calls)}}}",
                  f"\\newcommand{{\\{name}RunCount}}{{{len(made)}}}"]
    rng = random.Random(0)
    for base, variant in config.comparisons:
        per_case = []
        for task in config.tasks:
            for case in plugins.use_cases(task):
                a = [r for r in grouped[task, base, model] if r["run"]["case"] == case.id]
                b = [r for r in grouped[task, variant, model] if r["run"]["case"] == case.id]
                per_case.append({key: (mean(map(f, a)), mean(map(f, b))) for key, f in METRICS.items()})
        stem = macro(variant, "vs", base)
        lines.append(f"\\newcommand{{\\{stem}Cases}}{{{len(per_case)}}}")
        for key in METRICS:
            diffs = [b - a for a, b in (c[key] for c in per_case)]
            baseline = mean(a for a, _ in (c[key] for c in per_case))
            boots = sorted(mean(rng.choice(diffs) for _ in diffs) for _ in range(config.bootstrap))
            low, high = boots[int(0.025 * config.bootstrap)], boots[int(0.975 * config.bootstrap) - 1]
            fmt = SHOWN[key].replace(":", ":+")
            lines += [f"\\newcommand{{\\{stem}{key}Diff}}{{{fmt.format(mean(diffs))}}}",
                      f"\\newcommand{{\\{stem}{key}Pct}}{{{100 * mean(diffs) / baseline:+.1f}}}",
                      f"\\newcommand{{\\{stem}{key}Low}}{{{fmt.format(low)}}}",
                      f"\\newcommand{{\\{stem}{key}High}}{{{fmt.format(high)}}}",
                      f"\\newcommand{{\\{stem}{key}Lower}}{{{sum(d < 0 for d in diffs)}}}",
                      f"\\newcommand{{\\{stem}{key}Higher}}{{{sum(d > 0 for d in diffs)}}}"]
    rows = []
    for task in config.tasks:
        for i, harness in enumerate(names):
            made = grouped[task, harness, model]
            lines += [f"\\newcommand{{\\{macro(task, harness, key)}}}{{{SHOWN[key].format(mean(map(f, made)))}}}" for key, f in METRICS.items()]
            lines.append(f"\\newcommand{{\\{macro(task, harness, 'Look')}}}{{{mean(sum(map(looks, calls_of(r))) for r in made):.2f}}}")
            rows.append(f"{tex(task) if i == 0 else ''} & {tex(harness)} & {sum(map(right, made))}/{len(made)} & "
                        + " & ".join(SHOWN[k].format(mean(map(METRICS[k], made))) for k in ("Calls", "Input", "Output", "Seconds", "Cost"))
                        + f" & {mean(sum(map(looks, calls_of(r))) for r in made):.2f} \\\\" + (" \\midrule" if i == len(names) - 1 and task != config.tasks[-1] else ""))
    table = "\n".join([
        "\\begin{center}\\small",
        "\\begin{tabular}{llcrrrrrr}\\toprule",
        "Task & Harness & Right & Model calls & Input & Output & Latency (s) & Cost (\\$) & Look calls \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ])
    return lines, table + "\n"


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    extra, table = comparison(config, grouped)
    (HERE / "numbers.tex").write_text(numbers(config, grouped) + "\n".join(extra) + "\n", encoding="utf-8")
    (HERE / "compare.tex").write_text(table, encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, compare.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
