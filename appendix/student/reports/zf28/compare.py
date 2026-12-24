"""pi against pi-repl on the report's tasks, from the current runs in outputs/. make_numbers.py runs it with the tasks
of report.yaml, and its pending tasks (those whose runs are still to come) as red placeholder rows.

A run counts when it is of its task's current code, the benchmark's current version and its harness's current version.
Every case needs REPEATS such runs on both harnesses on DeepSeek V4.1 Flash, and one on GLM-5.3 Flash, or the script
fails naming the first missing one; when a case has more, its oldest count. Writes, beside it, compare.tex (a macro for
every number the comparison states), compare_table.tex (the comparison by model and task) and main_plot.pdf.

A case's value of a measure is its mean over the case's runs. The change is pi-repl's mean over the cases against pi's,
in %; its 95% interval is a percentile bootstrap that resamples the cases, each with both harnesses' values (10,000
resamples, seed 0). A
run that ended in an error counts as wrong, and its tokens, cost and seconds count as they were.
"""

import json
import random
import sys
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import run as bench  # noqa: E402

BASE, NEW = "pi", "pi-repl"
REPEATS = 3
# model -> (label in macros and tables, runs per case and harness)
MODELS = {"deepseek/deepseek-v4.1-flash-1017": ("DeepSeek", REPEATS), "z-ai/glm-5.3-flash": ("GLM", 1)}


def entries(result: dict, kind: str) -> list[str]:
    """The text of each entry of ``kind`` (tool_result, assistant_tool_call, tool_definitions) in the run's
    transcript.json, beside its result.json."""
    if "_entries" not in result:
        result["_entries"] = json.loads((result["_dir"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    return [e["content"] if isinstance(e["content"], str) else json.dumps(e["content"]) for e in result["_entries"] if e["type"] == kind]


def tool_results(result: dict) -> list[str]:
    return entries(result, "tool_result")


# measure -> how to read it from a run
MEASURES = {
    "input": lambda r: r["efficiency"]["tokens"]["input"],
    "uncached": lambda r: r["efficiency"]["tokens"]["input"] - r["efficiency"]["tokens"]["cached_input"],
    "output": lambda r: r["efficiency"]["tokens"]["output"],
    "cost": lambda r: r["efficiency"]["cost_usd"],
    "calls": lambda r: r["efficiency"]["model_calls"],
    "tools": lambda r: r["efficiency"]["tool_calls"],
    "seconds": lambda r: r["efficiency"]["seconds"]["total"],
    "text": lambda r: sum(map(len, tool_results(r))),
    "right": lambda r: float(r["result"]["error"] is None and r["result"]["check"]["correct"]),
}
WORDS = "Zero One Two Three Four Five Six Seven Eight Nine".split()


def current(tasks: list[str]) -> dict[tuple[str, str, str, str], list[dict]]:
    """(model, task, case, harness) -> its counted runs, oldest first."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in tasks}
    versions = {harness: bench.harness_version(harness) for harness in (BASE, NEW)}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        result["_dir"] = path.parent
        r = result["run"]
        if (r["model"] in MODELS and r["benchmark_version"] == version and hashes.get(r["task"]) == r["task_code_hash"]
                and versions.get(r["harness"]) == r["harness_version"]):
            found.setdefault((r["model"], r["task"], r["case"], r["harness"]), []).append(result)
    for model, (_, repeats) in MODELS.items():
        for task in tasks:
            for case in plugins.use_cases(task):
                for harness in (BASE, NEW):
                    runs = sorted(found.get((model, task, case.id, harness), []), key=lambda result: result["run"]["started_at"])
                    if len(runs) < repeats:
                        raise SystemExit(f"{task} case {case.id} has fewer than {repeats} current runs on {harness} and {model}")
                    found[model, task, case.id, harness] = runs[:repeats]
    return found


def case_values(found, model, tasks, harness, measure, repeat=None) -> list[float]:
    """Each case's mean of ``measure`` over its runs (or its run number ``repeat``, from 0), tasks and cases in order."""
    read = MEASURES[measure]
    runs = [found[model, task, case.id, harness] for task in tasks for case in plugins.use_cases(task)]
    return [read(made[repeat]) if repeat is not None else mean(map(read, made)) for made in runs]


def interval(base: list[float], new: list[float]) -> tuple[float, float]:
    """The 95% percentile bootstrap interval of the % change of the mean, resampling cases (paired)."""
    rng = random.Random(0)
    changes = []
    for _ in range(10_000):
        picked = rng.choices(range(len(base)), k=len(base))
        b, n = mean(base[i] for i in picked), mean(new[i] for i in picked)
        changes.append(100 * (n - b) / b)
    changes.sort()
    return changes[249], changes[9_749]


def compared(found, model, tasks, measure) -> dict[str, float]:
    """pi's and pi-repl's means per run, the % change of the mean and its 95% interval, and the cases pi-repl was lower."""
    base, new = case_values(found, model, tasks, BASE, measure), case_values(found, model, tasks, NEW, measure)
    low, high = interval(base, new)
    return {"base": mean(base), "new": mean(new), "change": 100 * (mean(new) - mean(base)) / mean(base), "low": low,
            "high": high, "lower": sum(n < b for b, n in zip(base, new)), "cases": len(base)}


def macro(*parts: str) -> str:
    text = " ".join(parts).replace("-", " ")
    words = "".join(WORDS[int(c)] if c.isdigit() else c for c in text).split()
    return "".join(word[:1].upper() + word[1:] for word in words)


def number(measure: str, value: float) -> str:
    if measure == "cost":
        return f"{value:.4f}"
    if measure in ("calls", "tools", "seconds"):
        return f"{value:.1f}"
    return f"{value:,.0f}"


def spread(found, model, tasks, harness, measure) -> float:
    """The run-to-run spread of ``measure``: each case's standard deviation over its runs as % of their mean, averaged."""
    read = MEASURES[measure]
    runs = [found[model, task, case.id, harness] for task in tasks for case in plugins.use_cases(task)]
    return mean(100 * stdev(map(read, made)) / mean(map(read, made)) for made in runs)


def signed(value: float) -> str:
    """A change in %, rounded, with its sign; a minus as math so LaTeX prints a minus sign, not a hyphen."""
    return f"{value:+.0f}".replace("-", "$-$")


def right(found, model, tasks, harness) -> str:
    runs = [r for task in tasks for case in plugins.use_cases(task) for r in found[model, task, case.id, harness]]
    return f"{sum(map(MEASURES['right'], runs)):.0f}/{len(runs)}"


def main(tasks: list[str], pending: list[str]) -> None:
    found = current(tasks)
    lines, rows = [], []
    groups = {**{task: [task] for task in tasks}, "all": tasks}
    for model, (label, repeats) in MODELS.items():
        rule = "\\midrule " if rows else ""
        rows.append(f"{rule}\\multicolumn{{9}}{{l}}{{\\emph{{{label}, {repeats} run{'s' if repeats > 1 else ''} per case}}}} \\\\")
        for group, members in groups.items():
            if group == "all":
                for task in pending:
                    rows.append(f"\\aw{{{task}}} & " + " & ".join(["\\aw{--}"] * 8) + " \\\\")
            cells = {}
            for measure in MEASURES:
                name = macro(label, group, measure)
                if measure == "right":
                    cells[measure] = (right(found, model, members, BASE), right(found, model, members, NEW))
                    lines += [f"\\newcommand{{\\{name}Base}}{{{cells[measure][0]}}}", f"\\newcommand{{\\{name}New}}{{{cells[measure][1]}}}"]
                    continue
                c = cells[measure] = compared(found, model, members, measure)
                lines += [
                    f"\\newcommand{{\\{name}Base}}{{{number(measure, c['base'])}}}",
                    f"\\newcommand{{\\{name}New}}{{{number(measure, c['new'])}}}",
                    f"\\newcommand{{\\{name}Change}}{{{signed(c['change'])}\\%}}",
                    f"\\newcommand{{\\{name}Size}}{{{abs(c['change']):.0f}\\%}}",
                    f"\\newcommand{{\\{name}Low}}{{{signed(c['low'])}\\%}}",
                    f"\\newcommand{{\\{name}High}}{{{signed(c['high'])}\\%}}",
                    f"\\newcommand{{\\{name}Lower}}{{{c['lower']}/{c['cases']}}}",
                ]
            for measure in ("input", "cost"):
                if repeats > 1:
                    for harness, key in ((BASE, "Base"), (NEW, "New")):
                        lines.append(f"\\newcommand{{\\{macro(label, group, measure, 'spread')}{key}}}{{{spread(found, model, members, harness, measure):.0f}\\%}}")
                for repeat in range(repeats if repeats > 1 else 0):
                    base = mean(case_values(found, model, members, BASE, measure, repeat))
                    new = mean(case_values(found, model, members, NEW, measure, repeat))
                    lines.append(f"\\newcommand{{\\{macro(label, group, measure, 'repeat', WORDS[repeat + 1])}Change}}{{{signed(100 * (new - base) / base)}\\%}}")
            shown = []
            for measure in ("input", "cost"):
                c = cells[measure]
                shown += [number(measure, c["base"]), number(measure, c["new"]), f"{signed(c['change'])}\\% [{signed(c['low'])}, {signed(c['high'])}]"]
            title = f"all {len(members)} tasks" if group == "all" else group
            rule = "\\midrule " if group == "all" else ""
            rows.append(f"{rule}{title} & {' & '.join(shown)} & {cells['right'][0]} & {cells['right'][1]} \\\\")
    table = [
        "\\begin{tabular}{lrrlrrlcc}\\toprule",
        "& \\multicolumn{3}{c}{Input tokens per run} & \\multicolumn{3}{c}{Cost per run (\\$)} & \\multicolumn{2}{c}{Runs right} \\\\",
        "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\\cmidrule(lr){8-9}",
        "Task & pi & pi-repl & Change [95\\% CI] & pi & pi-repl & Change [95\\% CI] & pi & pi-repl \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}",
    ]
    lines += facts(found, tasks)
    (HERE / "compare.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "compare_table.tex").write_text("\n".join(table) + "\n", encoding="utf-8")
    figure(found, tasks)
    print(f"wrote compare.tex, compare_table.tex and main_plot.pdf in {HERE}")


def facts(found, tasks: list[str]) -> list[str]:
    """On DeepSeek: the characters of each harness's tool definitions, sent with every model call (\\SchemaBase,
    \\SchemaNew); of currency-exchange's runs, those whose Python could not verify the ECB site's certificate
    (\\CertErrorsBase, \\CertErrorsNew), pi-repl's mean characters of tool results holding that error per run
    (\\CertErrorText) and its runs that turned certificate checks off (\\CertOff) or ran curl (\\CertCurl); the calls
    per run whose code holds a URL on oscar-film-finder (\\OscarFetchBase, \\OscarFetchNew); and pi-repl's slowest run
    (\\SlowestTask, \\SlowestCase, \\SlowestSeconds, \\SlowestToolSeconds) and its mean seconds per run without it
    (\\SecondsWithoutSlowest)."""
    model, lines = next(iter(MODELS)), []
    for harness, key in ((BASE, "Base"), (NEW, "New")):
        first = found[model, tasks[0], plugins.use_cases(tasks[0])[0].id, harness][0]
        lines.append(f"\\newcommand{{\\Schema{key}}}{{{sum(map(len, entries(first, 'tool_definitions'))):,}}}")
    if "currency-exchange" in tasks:
        task = "currency-exchange"
        for harness, key in ((BASE, "Base"), (NEW, "New")):
            runs = [r for case in plugins.use_cases(task) for r in found[model, task, case.id, harness]]
            hit = [sum(len(t) for t in tool_results(r) if "CERTIFICATE_VERIFY_FAILED" in t) for r in runs]
            lines.append(f"\\newcommand{{\\CertErrors{key}}}{{{sum(h > 0 for h in hit)}/{len(runs)}}}")
            if harness == NEW:
                code = [" ".join(entries(r, "assistant_tool_call")) for r in runs]
                off = sum(any(k in c for k in ("_create_unverified_context", "CERT_NONE", "verify=False")) for c in code)
                lines += [f"\\newcommand{{\\CertErrorText}}{{{mean(hit):,.0f}}}", f"\\newcommand{{\\CertOff}}{{{off}/{len(runs)}}}",
                          f"\\newcommand{{\\CertCurl}}{{{sum('curl' in c for c in code)}/{len(runs)}}}"]
    if "oscar-film-finder" in tasks:
        task = "oscar-film-finder"
        for harness, key in ((BASE, "Base"), (NEW, "New")):
            runs = [r for case in plugins.use_cases(task) for r in found[model, task, case.id, harness]]
            fetches = mean(sum("http" in call for call in entries(r, "assistant_tool_call")) for r in runs)
            lines.append(f"\\newcommand{{\\OscarFetch{key}}}{{{fetches:.1f}}}")
    runs = [r for task in tasks for case in plugins.use_cases(task) for r in found[model, task, case.id, NEW]]
    slowest = max(runs, key=MEASURES["seconds"])
    lines += [f"\\newcommand{{\\SlowestTask}}{{{slowest['run']['task']}}}", f"\\newcommand{{\\SlowestCase}}{{{slowest['run']['case']}}}",
              f"\\newcommand{{\\SlowestSeconds}}{{{slowest['efficiency']['seconds']['total']:.0f}}}",
              f"\\newcommand{{\\SlowestToolSeconds}}{{{slowest['efficiency']['seconds']['tools']:.0f}}}",
              f"\\newcommand{{\\SecondsWithoutSlowest}}{{{mean(MEASURES['seconds'](r) for r in runs if r is not slowest):.1f}}}"]
    return lines


def figure(found, tasks: list[str]) -> None:
    """On DeepSeek, per task and over all the tasks, the change from pi to pi-repl in input tokens, output tokens and cost
    per run, with 95% intervals. Colors are the first three slots of the dataviz reference palette (validated: worst
    adjacent CVD Delta E 12.6); two sit below 3:1 contrast on white, so compare_table.tex and the text carry the values."""
    model = next(iter(MODELS))
    shown = {"input": "Input tokens", "output": "Output tokens", "cost": "Cost"}
    colors = ["#257de0", "#f47230", "#00b894"]
    ink, muted = "#191919", "#666666"
    groups = [*tasks, "all"]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    width = 0.8 / len(shown)
    for i, (measure, label) in enumerate(shown.items()):
        c = [compared(found, model, tasks if group == "all" else [group], measure) for group in groups]
        xs = [g + (i - 1) * width for g in range(len(groups))]
        ys = [x["change"] for x in c]
        ax.bar(xs, ys, width, color=colors[i], edgecolor="white", linewidth=1.5, label=label, zorder=2)
        ax.errorbar(xs, ys, yerr=[[y - x["low"] for y, x in zip(ys, c)], [x["high"] - y for y, x in zip(ys, c)]],
                    fmt="none", ecolor=ink, elinewidth=0.8, capsize=2, zorder=3)
    ax.axhline(0, color=ink, linewidth=0.8, zorder=4)
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.6, zorder=0)
    ax.set_xticks(range(len(groups)), [*tasks, f"all {len(tasks)} tasks"], rotation=15, ha="right", fontsize=8, color=ink)
    ax.tick_params(axis="y", labelsize=8, colors=muted)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("pi-repl against pi (% change per run)", fontsize=8, color=muted)
    ax.legend(fontsize=8, frameon=False, ncol=3, loc="lower left", bbox_to_anchor=(0, 1), labelcolor=ink)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.spines["left"].set_color("#cccccc")
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


