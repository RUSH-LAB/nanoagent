"""The report's numbers, Task 0 tables, comparison table and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/lh111/make_numbers.py

Adapted from announcement/report-template/make_numbers.py. It reads report.yaml beside it and writes, beside it,
numbers.tex (a macro for every number the report states), task0.tex (one table per task), compare.tex (the harness
comparison, per task) and main_plot.pdf. A run counts when it is of its task's current code and the benchmark's current
version, as in ./run.sh view. A run that ended in an error (a 429 from the provider, say) is a failure, with its error as
the reason.

What changed from the template:
  * Tool calls are reported everywhere (the primary metric of our hypothesis).
  * A (harness, model) pair with no current run at all is left out (codex-lean ran on the first model only); a pair with
    some runs must still have every case of every task, or the script fails naming the first missing one.
  * compare: [baseline, method] in report.yaml adds compare.tex, per-task macros for both harnesses on the first model,
    the relative changes, and the stability measures over repeats (per-repeat means and within-case spread).
  * Task 0 lists failed runs that share a reason once, with their cases together.
"""

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, pstdev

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
    compare: list[str] = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def breakable(text: str) -> str:
    """Text LaTeX may break after any comma or colon, for long error messages such as JSON."""
    return text.replace(",", ",\\allowbreak{}").replace(":", ":\\allowbreak{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, for every pair that has any; such a pair must cover every case."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for harness in config.harnesses:
        for model in config.models:
            if not any(key[2] == harness and key[3] == model for key in found):
                print(f"no current runs on {harness} and {model}: left out")
                continue
            for task in config.tasks:
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    if not (made := found.get((task, case.id, harness, model))):
                        raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                    grouped[task, harness, model] += sorted(made, key=lambda r: r["run"]["started_at"])
    return grouped


def pairs(config: ReportConfig, grouped) -> list[tuple[str, str]]:
    return [(h, m) for m in config.models for h in config.harnesses if (config.tasks[0], h, m) in grouped]


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    return result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, mean tool calls, tokens and seconds per run, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "calls": mean(r["efficiency"]["tool_calls"] for r in results),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def formatted(s: dict[str, float]) -> dict[str, str]:
    return {"Runs": str(s["runs"]), "Right": str(s["right"]), "Accuracy": f"{100 * s['right'] / s['runs']:.0f}",
            "Calls": f"{s['calls']:.2f}", "Cached": f"{s['cached']:,.0f}", "Input": f"{s['input']:,.0f}",
            "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.2f}", "Cost": f"{s['cost']:.2f}"}


def change(new: float, old: float) -> str:
    """The relative change from old to new, in percent, signed."""
    return f"{100 * (new - old) / old:+.1f}"


def by_repeat(results: list[dict]) -> dict[int, list[dict]]:
    """Each case's runs in the order they started, numbered 1, 2, 3 ... within the case."""
    cases: dict[tuple[str, str], list[dict]] = {}
    for r in results:
        cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r)
    out: dict[int, list[dict]] = {}
    for made in cases.values():
        for i, r in enumerate(sorted(made, key=lambda r: r["run"]["started_at"]), 1):
            out.setdefault(i, []).append(r)
    return out


def spread(results: list[dict], measure) -> float:
    """The mean over cases of the population standard deviation of ``measure`` across that case's runs."""
    cases: dict[tuple[str, str], list[float]] = {}
    for r in results:
        cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(measure(r))
    return mean(pstdev(v) for v in cases.values() if len(v) > 1)


def numbers(config: ReportConfig, grouped) -> str:
    """Overall macros per harness and model (e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenCalls); with compare, per-task
    macros on the first model (e.g. \\CodexLeanPtTradeReplayCalls), changes (e.g. \\ChangeCalls) and stability."""
    lines = []
    for harness, model in pairs(config, grouped):
        s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
        lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in formatted(s).items()]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    if config.compare:
        base, method = config.compare
        model = config.models[0]
        for harness in (base, method):
            for task in config.tasks:
                s = stats(grouped[task, harness, model])
                lines += [f"\\newcommand{{\\{macro(harness, task)}{key}}}{{{value}}}" for key, value in formatted(s).items()]
            every_h = [r for task in config.tasks for r in grouped[task, harness, model]]
            for i, made in sorted(by_repeat(every_h).items()):
                s = stats(made)
                lines += [f"\\newcommand{{\\{macro(harness, 'repeat', str(i))}{key}}}{{{value}}}" for key, value in formatted(s).items()]
            lines += [f"\\newcommand{{\\{macro(harness, 'spread calls')}}}{{{spread(every_h, lambda r: r['efficiency']['tool_calls']):.2f}}}",
                      f"\\newcommand{{\\{macro(harness, 'spread input')}}}{{{spread(every_h, lambda r: r['efficiency']['tokens']['input']):,.0f}}}"]
        b = stats([r for task in config.tasks for r in grouped[task, base, model]])
        m = stats([r for task in config.tasks for r in grouped[task, method, model]])
        for key in ("calls", "input", "output", "seconds", "cost"):
            lines.append(f"\\newcommand{{\\Change{key.capitalize()}}}{{{change(m[key], b[key])}}}")
        for task in config.tasks:
            bt, mt = stats(grouped[task, base, model]), stats(grouped[task, method, model])
            lines += [f"\\newcommand{{\\{macro('change calls', task)}}}{{{change(mt['calls'], bt['calls'])}}}",
                      f"\\newcommand{{\\{macro('change input', task)}}}{{{change(mt['input'], bt['input'])}}}"]
        fewer = sum(stats(grouped[t, method, model])["calls"] < stats(grouped[t, base, model])["calls"] for t in config.tasks)
        less = sum(stats(grouped[t, method, model])["input"] < stats(grouped[t, base, model])["input"] for t in config.tasks)
        lines += [f"\\newcommand{{\\TasksFewerCalls}}{{{fewer}}}", f"\\newcommand{{\\TasksLessInput}}{{{less}}}",
                  f"\\newcommand{{\\NumTasks}}{{{len(config.tasks)}}}"]
    return "\n".join(lines) + "\n"


def task0(config: ReportConfig, grouped) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then every failed run with the verifier's reason or the harness's error."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for harness, model in pairs(config, grouped):
            made = grouped[task, harness, model]
            s = stats(made)
            rows.append(f"{tex(short(model))} & {tex(harness)} & {s['calls']:.2f} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
            # Every failed run, with runs that failed for the same reason listed once, their cases together.
            reasons: dict[str, list[str]] = {}
            for r in made:
                if not right(r):
                    reasons.setdefault(why(r), []).append(r["run"]["case"])
            for reason, cases in reasons.items():
                label = f"case {cases[0]}" if len(cases) == 1 else f"{len(cases)} runs, cases {', '.join(sorted(set(cases)))}"
                failures.append(f"{tex(short(model))}, {tex(harness)}, {label}: {breakable(tex(reason))}")
        parts += [
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\footnotesize",
            "\\begin{tabular}{llrrrrcr}\\toprule",
            "Model & Harness & Calls & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\noindent Failures: " + ("; ".join(failures) if failures else "none") + ".\n",
        ]
    return "\n".join(parts)


def compare_table(config: ReportConfig, grouped) -> str:
    """The baseline against the method on the first model, a row per task and a total: runs right, tool calls, input
    tokens and latency."""
    base, method = config.compare
    model = config.models[0]
    rows = []
    for task in [*config.tasks, None]:
        tasks = config.tasks if task is None else [task]
        b = stats([r for t in tasks for r in grouped[t, base, model]])
        m = stats([r for t in tasks for r in grouped[t, method, model]])
        name = "\\midrule All" if task is None else tex(task)
        rows.append(f"{name} & {b['right']}/{b['runs']} & {m['right']}/{m['runs']} & {b['calls']:.2f} & {m['calls']:.2f} & "
                    f"{b['input']:,.0f} & {m['input']:,.0f} & {change(m['input'], b['input'])}\\% & {b['seconds']:.1f} & {m['seconds']:.1f} \\\\")
    return "\n".join([
        "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{4pt}",
        "\\begin{tabular}{lrrrrrrrrr}\\toprule",
        f" & \\multicolumn{{2}}{{c}}{{Right}} & \\multicolumn{{2}}{{c}}{{Tool calls}} & \\multicolumn{{3}}{{c}}{{Input tokens}} & \\multicolumn{{2}}{{c}}{{Latency (s)}} \\\\",
        f"Task & {tex(base)} & {tex(method)} & {tex(base)} & {tex(method)} & {tex(base)} & {tex(method)} & change & {tex(base)} & {tex(method)} \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]) + "\n"


# Categorical slots 1-3 of the dataviz skill's validated default palette (blue, orange, aqua), in fixed order.
SERIES = ["#257de0", "#f47230", "#00b894"]
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def figure(config: ReportConfig, grouped) -> None:
    """Two panels on the first model, by task, a bar per harness: the mean tool calls and the mean input tokens per run
    (runs right are in compare.tex and task0.tex). Both axes start at zero."""
    model = config.models[0]
    harnesses = [h for h, m in pairs(config, grouped) if m == model and (not config.compare or h in config.compare)]
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": TEXT,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    fig, panels = plt.subplots(2, 1, figsize=(7, 4.8), sharex=True)
    width = 0.8 / len(harnesses)
    rows = [("Tool calls per run", lambda x: x["calls"]),
            ("Input tokens per run", lambda x: x["input"])]
    for i, harness in enumerate(harnesses):
        xs = [t + (i - (len(harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        runs_each = s[0]["runs"] // max(1, len(plugins.use_cases(config.tasks[0])))
        for ax, (_, value) in zip(panels, rows):
            ax.bar(xs, [value(x) for x in s], width, color=SERIES[i], edgecolor="white", linewidth=1,
                   label=f"{harness} ({runs_each} run{'s' if runs_each > 1 else ''} per case)")
    for ax, (label, _) in zip(panels, rows):
        ax.set_ylabel(label)
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    panels[1].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k"))
    panels[-1].set_xticks(range(len(config.tasks)), [t.removeprefix("pt-") for t in config.tasks], rotation=25, ha="right")
    handles, labels = panels[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=len(harnesses), frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(HERE / "main_plot.pdf")


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    if config.compare:
        (HERE / "compare.tex").write_text(compare_table(config, grouped), encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex{', compare.tex' if config.compare else ''} and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
