"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (Task 0 over all tasks), task0_tasks.tex (one table per task, with its failed
runs), compare.tex (the variant against its base, per task) and main_plot.pdf. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import importlib.util
import json
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from enum import Enum
from math import log, sqrt
from pathlib import Path
from random import Random
from statistics import mean

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()


class NetID(Enum):
    """The team's members, whose own tasks report.yaml's groups lists."""

    am555 = "am555"
    fs72 = "fs72"


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    # The harness comparison (sections 5-8): our variant and the harness it builds on, both among `harnesses`.
    base: str | None = None
    variant: str | None = None
    # Each team member's tasks, for the comparison's numbers per member.
    groups: dict[NetID, list[str]] | None = None


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one. A run is current when
    it is of its task's current code, the benchmark's version and its harness's current version (a variant's version
    changes with every edit to its folder)."""
    import run as benchmark_run  # benchmark/run.py, for each harness's current version

    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    harness_versions = {harness: benchmark_run.harness_version(harness) for harness in config.harnesses}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if (run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]
                and harness_versions.get(run["harness"]) == run["harness_version"]):
            result["folder"] = path.parent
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
    """The verifier's reason, or the harness's error; a provider error's JSON body is shortened to its message."""
    error = result["result"]["error"]
    if error is None:
        return result["result"]["check"]["reason"]
    head, brace, body = error.partition(": {")
    if not brace:
        return error
    try:
        detail = json.loads("{" + body)
    except json.JSONDecodeError:
        return head
    inner = detail.get("error") or {}
    message = (inner.get("metadata") or detail.get("metadata") or {}).get("raw") or inner.get("message") or ""
    return f"{head}: {message.split('. ')[0]}" if message else head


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
        "tools": mean(r["efficiency"]["tool_calls"] for r in results),
        "calls": mean(r["efficiency"]["model_calls"] for r in results),
    }


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; for each task, its mean tool calls on codex and the first model (the course's difficulty measure), e.g.
    \\TonylexfiDriftPlanToolCalls; for each model, the harnesses using the most and the fewest input tokens per run;
    then \\TotalRuns and \\TotalCost of every run counted."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            values = {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}",
                      "ToolCalls": f"{s['tools']:.1f}", "ModelCalls": f"{s['calls']:.1f}",
                      "InputPerCall": f"{s['input'] / s['calls']:,.0f}", "CachedShare": f"{100 * s['cached'] / s['input']:.0f}"}
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    if "codex" in config.harnesses:
        for task in config.tasks:
            lines.append(f"\\newcommand{{\\{macro(task)}ToolCalls}}{{{stats(grouped[task, 'codex', config.models[0]])['tools']:.1f}}}")
    for model in config.models:
        made = [r for task in config.tasks for h in config.harnesses if h != config.variant for r in grouped[task, h, model]]
        failed = [r for r in made if not right(r)]
        errors = [r for r in failed if r["result"]["error"] is not None]
        no_block = [r for r in failed if r["result"]["error"] is None and "has no <answer>" in r["result"]["check"]["reason"]]
        lines += [f"\\newcommand{{\\{macro(short(model))}Failed}}{{{len(failed)}}}",
                  f"\\newcommand{{\\{macro(short(model))}Errors}}{{{len(errors)}}}",
                  f"\\newcommand{{\\{macro(short(model))}RateLimited}}{{{sum(' with 429' in r['result']['error'] for r in errors)}}}",
                  f"\\newcommand{{\\{macro(short(model))}NoAnswerBlock}}{{{len(no_block)}}}",
                  f"\\newcommand{{\\{macro(short(model))}WrongAnswer}}{{{len(failed) - len(errors) - len(no_block)}}}"]
        inputs = {h: stats([r for task in config.tasks for r in grouped[task, h, model]])["input"] for h in config.harnesses}
        most, fewest = max(inputs, key=inputs.get), min(inputs, key=inputs.get)
        lines += [f"\\newcommand{{\\{macro(short(model))}MostInputHarness}}{{{most}}}",
                  f"\\newcommand{{\\{macro(short(model))}FewestInputHarness}}{{{fewest}}}",
                  f"\\newcommand{{\\{macro(short(model))}InputSpread}}{{{inputs[most] / inputs[fewest]:.1f}}}"]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    return "\n".join(lines) + "\n"


def failure_kind(result: dict) -> str:
    """Why a failed run failed, in a few words: the benchmark's time limit, a provider's rate limit, another harness
    error, a reply without the answer block, a missing output file, or a wrong answer."""
    error = result["result"]["error"]
    if error is not None:
        return "900 s limit" if "timed out" in error else "provider 429" if " with 429" in error else "harness error"
    reason = result["result"]["check"]["reason"]
    if "has no <answer>" in reason:
        return "no answer block"
    return "no output file" if "missing from the working folder" in reason or "there is no " in reason else "wrong answer"


def clip(text: str, width: int = 80) -> str:
    """A verifier reason on one line, cut at a word to about ``width`` characters and set in LaTeX, with an ellipsis if cut."""
    text = " ".join(text.split())
    return tex(text) if len(text) <= width else tex(text[:width].rsplit(" ", 1)[0]) + "\\,\\ldots"


def cases(results: list[dict]) -> str:
    """The cases of some runs in order, a case that failed more than once with its count: 002, 004 x3."""
    counts: dict[str, int] = {}
    for r in sorted(results, key=lambda r: r["run"]["case"]):
        counts[r["run"]["case"]] = counts.get(r["run"]["case"], 0) + 1
    return ", ".join(case + (f"\\,$\\times${n}" if n > 1 else "") for case, n in counts.items())


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """Task 0 over the reference harnesses (the variant's runs are the comparison's): a table over all tasks (task0.tex),
    and one table per task (task0_tasks.tex), each a block per model with a row per harness, giving the mean of each measurement over its runs
    and the runs right, and below it where the failed runs failed and why: per harness and model, the failures by kind
    with their cases, and the first wrong answer's verifier reason as an example."""
    reference = [h for h in config.harnesses if h != config.variant]
    head = ["\\begin{center}\\small", "\\begin{tabular}{lrrrcr}\\toprule",
            "Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule"]

    def block(tasks: list[str]) -> list[str]:
        rows = []
        for i, model in enumerate(config.models):
            rows += (["\\midrule"] if i else []) + [f"\\multicolumn{{6}}{{l}}{{\\textit{{{tex(short(model))}}}}} \\\\"]
            for harness in reference:
                s = stats([r for task in tasks for r in grouped[task, harness, model]])
                rows.append(f"\\quad {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & "
                            f"{s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
        return [*head, *rows, "\\bottomrule\\end{tabular}\\end{center}"]

    summary = "\n".join(["\\begin{table}[tbp]", "\\caption{Task 0 over all tasks: the mean per run of cached, input and output tokens "
                         "and of latency, and the runs right, for each model and reference harness.}\\label{tab:task0}",
                         *block(config.tasks), "\\end{table}"]) + "\n"
    parts = []
    for task in config.tasks:
        failures = []
        for model in config.models:
            for harness in reference:
                made = grouped[task, harness, model]
                failed = [r for r in made if not right(r)]
                if not failed:
                    continue
                kinds: dict[str, list[dict]] = {}
                for r in failed:
                    kinds.setdefault(failure_kind(r), []).append(r)
                pieces = [f"{kind} ({cases(runs)})" + (f", e.g.\\ \\emph{{{clip(why(runs[0]))}}}" if kind == "wrong answer" else "")
                          for kind, runs in kinds.items()]
                failures.append(f"\\item {tex(harness)}, {tex(short(model))}, {len(failed)} of {len(made)}: " + "; ".join(pieces) + ".")
        parts += ["\\needspace{18\\baselineskip}", f"\\paragraph{{\\texttt{{{tex(task)}}}.}}", *block([task])]
        parts += (["\\needspace{5\\baselineskip}{\\footnotesize\\noindent Failed runs (cases):", "\\begin{itemize}\\setlength{\\itemsep}{0pt}\\setlength{\\parskip}{0pt}",
                   *failures, "\\end{itemize}}"] if failures else ["{\\footnotesize\\noindent No failed runs.\\par}"]) + [""]
    return summary, "\n".join(parts)


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The share of runs right and the mean input tokens per run, by task, a bar per harness, on the first model."""
    model = config.models[0]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
    width = 0.8 / len(config.harnesses)
    for i, harness in enumerate(config.harnesses):
        xs = [t + (i - (len(config.harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        top.bar(xs, [100 * x["right"] / x["runs"] for x in s], width, label=harness)
        bottom.bar(xs, [x["input"] for x in s], width)
    top.set_ylabel("Runs right (%)")
    top.set_ylim(0, 122)  # room above the bars for the legend
    top.set_yticks(range(0, 101, 20))
    bottom.set_ylabel("Input tokens per run")
    bottom.set_yscale("log")  # input per run spans an order of magnitude across the tasks
    bottom.set_xticks(range(len(config.tasks)), config.tasks, rotation=30, ha="right", fontsize=7)
    top.legend(fontsize=8, ncol=len(config.harnesses), loc="upper center")
    top.set_title(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


def interval(pairs: list[tuple[float, float]], change, seed: int = 0, draws: int = 2000) -> tuple[float, float]:
    """A 95% bootstrap interval of change(bases, variants) over the per-case (base mean, variant mean) pairs, resampling
    cases with a fixed seed, so that it measures the same change the headline number states."""
    rng = Random(seed)
    values = []
    for _ in range(draws):
        drawn = [rng.choice(pairs) for _ in pairs]
        values.append(change([b for b, _ in drawn], [v for _, v in drawn]))
    values.sort()
    return values[int(0.025 * draws)], values[int(0.975 * draws) - 1]


def difference(bases: list[float], variants: list[float]) -> float:
    return mean(variants) - mean(bases)


def percent(bases: list[float], variants: list[float]) -> float:
    return 100 * (sum(variants) - sum(bases)) / sum(bases)


def outcomes(results: list[dict]) -> dict[str, int]:
    """How many runs were right, ended in an error, ended with no <answer> block, or answered wrong."""
    errors = sum(r["result"]["error"] is not None for r in results)
    no_block = sum(r["result"]["error"] is None and "has no <answer>" in r["result"]["check"]["reason"] for r in results)
    right_ = sum(map(right, results))
    return {"Right": right_, "Errors": errors, "NoBlock": no_block, "Wrong": len(results) - right_ - errors - no_block}


def tool_kinds(result: dict) -> tuple[int, int]:
    """(read calls, script calls) of a Claude Code run, from its transcript: a Bash command that runs python is a
    script; any other Bash command, and Read, Glob, Grep or LS, is a read (the Skill tool, loading the skill, is
    neither)."""
    entries = json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    reads = scripts = 0
    for entry in entries:
        if entry["type"] != "assistant_tool_call":
            continue
        name, arguments = entry["content"].get("name"), entry["content"].get("arguments") or {}
        if name == "Bash" and "python" in str(arguments.get("command", "")):
            scripts += 1
        elif name in ("Bash", "Read", "Glob", "Grep", "LS"):
            reads += 1
    return reads, scripts


def pooled(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], model: str, tasks: list[str]) -> dict:
    """The variant against its base on one model over some tasks: each harness's runs, runs right, mean calls, input,
    cost and seconds, the changes (calls in calls, input and cost in percent of the base's mean) with 95% bootstrap
    intervals over the tasks' cases, and how the runs that were not right failed."""
    base = stats([r for task in tasks for r in grouped[task, config.base, model]])
    var = stats([r for task in tasks for r in grouped[task, config.variant, model]])
    diffs = {"calls": [], "input": [], "cost": [], "right": []}
    for task in tasks:
        for case in plugins.use_cases(task):
            b = [r for r in grouped[task, config.base, model] if r["run"]["case"] == case.id]
            v = [r for r in grouped[task, config.variant, model] if r["run"]["case"] == case.id]
            sb, sv = stats(b), stats(v)
            diffs["calls"].append((sb["calls"], sv["calls"]))
            diffs["input"].append((sb["input"], sv["input"]))
            diffs["cost"].append((sb["cost"] / sb["runs"], sv["cost"] / sv["runs"]))
            diffs["right"].append((100 * sb["right"] / sb["runs"], 100 * sv["right"] / sv["runs"]))
    values = {"BaseRuns": base["runs"], "BaseRight": base["right"], "VariantRuns": var["runs"], "VariantRight": var["right"],
              "BaseCalls": f"{base['calls']:.1f}", "VariantCalls": f"{var['calls']:.1f}",
              "BaseInput": f"{base['input']:,.0f}", "VariantInput": f"{var['input']:,.0f}",
              "BaseCostPerRun": f"{1000 * base['cost'] / base['runs']:.2f}", "VariantCostPerRun": f"{1000 * var['cost'] / var['runs']:.2f}",
              "BaseSeconds": f"{base['seconds']:.1f}", "VariantSeconds": f"{var['seconds']:.1f}",
              "CallsChange": f"{var['calls'] - base['calls']:+.1f}", "InputChange": f"{100 * (var['input'] - base['input']) / base['input']:+.0f}",
              "CostChange": f"{100 * (var['cost'] / var['runs'] - base['cost'] / base['runs']) / (base['cost'] / base['runs']):+.0f}",
              "RightChange": f"{100 * (var['right'] / var['runs'] - base['right'] / base['runs']):+.1f}", "Cases": len(diffs["calls"])}
    for who, harness in (("Base", config.base), ("Variant", config.variant)):
        kinds = outcomes([r for task in tasks for r in grouped[task, harness, model]])
        values |= {f"{who}{key}": value for key, value in kinds.items() if key != "Right"}
    for key, fmt, change in (("calls", "{:+.1f}", difference), ("input", "{:+.0f}", percent), ("cost", "{:+.0f}", percent),
                             ("right", "{:+.1f}", difference)):
        low, high = interval(diffs[key], change)
        values[f"{key.capitalize()}Low"], values[f"{key.capitalize()}High"] = fmt.format(low), fmt.format(high)
    return values


def compare(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """The variant against its base, per model over all tasks (macros such as \\CmpQwenThreeSevenFlashInputChange, a
    percent change of the mean, with a 95% bootstrap interval over cases), over each member's tasks (the same keys after
    the member's NetID, as in \\CmpQwenThreeSevenFlashFsSevenTwoInputChange) and per task (compare.tex, one table with a
    block per model)."""
    lines, parts = [], []
    for model in config.models:
        name = "Cmp" + macro(short(model))
        lines += [f"\\newcommand{{\\{name}{key}}}{{{value}}}" for key, value in pooled(config, grouped, model, config.tasks).items()]
        for netid, tasks in (config.groups or {}).items():
            lines += [f"\\newcommand{{\\{name}{macro(netid.value)}{key}}}{{{value}}}" for key, value in pooled(config, grouped, model, tasks).items()]
        rows = []
        for task in config.tasks:
            b, v = stats(grouped[task, config.base, model]), stats(grouped[task, config.variant, model])
            per_task = {"BaseRight": b["right"], "VariantRight": v["right"], "Runs": b["runs"],
                        "BaseCalls": f"{b['calls']:.1f}", "VariantCalls": f"{v['calls']:.1f}",
                        "InputChange": f"{100 * (v['input'] - b['input']) / b['input']:+.0f}"}
            for who, made in (("Base", grouped[task, config.base, model]), ("Variant", grouped[task, config.variant, model])):
                per_task[f"{who}NoBlock"], per_task[f"{who}Errors"] = outcomes(made)["NoBlock"], outcomes(made)["Errors"]
                per_task[f"{who}MaxCalls"] = max(r["efficiency"]["model_calls"] for r in made)
                per_task[f"{who}MaxInput"] = f"{max(r['efficiency']['tokens']['input'] for r in made):,}"
                kinds = [tool_kinds(r) for r in made]
                per_task[f"{who}Reads"] = f"{mean(k[0] for k in kinds):.1f}"
                per_task[f"{who}Scripts"] = f"{mean(k[1] for k in kinds):.1f}"
            lines += [f"\\newcommand{{\\{name}{macro(task)}{key}}}{{{value}}}" for key, value in per_task.items()]
            rows.append(f"{tex(task)} & {b['right']}/{b['runs']} $\\to$ {v['right']}/{v['runs']} & {b['calls']:.1f} $\\to$ {v['calls']:.1f} & "
                        f"{b['input']:,.0f} $\\to$ {v['input']:,.0f} & {100 * (v['input'] - b['input']) / b['input']:+.0f}\\% & "
                        f"{1000 * b['cost'] / b['runs']:.2f} $\\to$ {1000 * v['cost'] / v['runs']:.2f} \\\\")
        parts += (["\\midrule"] if parts else []) + [f"\\multicolumn{{6}}{{l}}{{\\textit{{{tex(short(model))}}}}} \\\\", *rows]
    table = ["\\begin{table}[tbp]\\centering\\small\\setlength{\\tabcolsep}{4pt}",
             f"\\caption{{\\texttt{{{tex(config.base)}}} $\\to$ \\texttt{{{tex(config.variant)}}} per task and model: runs right, mean model "
             "calls and input tokens per run, the change in input, and cost per 1,000 runs.}\\label{tab:compare}",
             "\\begin{tabular}{lccrrc}\\toprule", "Task & Right & Model calls & Input tokens & Change & Cost (\\$/1k runs) \\\\\\midrule",
             *parts, "\\bottomrule\\end{tabular}\\end{table}\n"]
    return "\n".join(lines) + "\n", "\n".join(table)


CONFIDENCE = 0.95
SHINGLE = 8


def scopes(config: ReportConfig) -> list[tuple[str, list[str]]]:
    """The task sets a number is reported over: all tasks (no suffix), then each member's (the NetID's macro name)."""
    return [("", config.tasks), *((macro(netid.value), tasks) for netid, tasks in (config.groups or {}).items())]


def bounds(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Hoeffding's and Chernoff's bounds on the share of runs right, per model over all tasks and over each member's
    (macros such as \\BoundQwenThreeSevenFlashDiff and \\BoundQwenThreeSevenFlashFsSevenTwoDiff, in points): how far one
    harness's share can be from its mean over these cases (Single), how far the base-to-variant difference can be (Diff,
    the two-sample bound sqrt(ln(2/delta)(1/n + 1/m)/2)), the runs per harness that would make Diff as narrow as the
    difference observed (Needed), and, for a harness with no failure in n runs, the failure rate above which that would
    happen less than 1 - CONFIDENCE of the time: ln(1/delta)/n by Chernoff, since (1-p)^n <= e^(-pn) (ZeroFail), against
    Hoeffding's one-sided sqrt(ln(1/delta)/(2n)) (OneSided)."""
    delta = 1 - CONFIDENCE
    lines = []
    for model in config.models:
        for suffix, tasks in scopes(config):
            base = [r for task in tasks for r in grouped[task, config.base, model]]
            var = [r for task in tasks for r in grouped[task, config.variant, model]]
            n, m = len(base), len(var)
            observed = sum(map(right, var)) / m - sum(map(right, base)) / n
            values = {"Confidence": f"{100 * CONFIDENCE:.0f}", "Single": f"{100 * sqrt(log(2 / delta) / (2 * n)):.0f}",
                      "Diff": f"{100 * sqrt(log(2 / delta) * (1 / n + 1 / m) / 2):.0f}", "Observed": f"{100 * observed:+.1f}",
                      "Needed": f"{round(log(2 / delta) / observed ** 2, -2):,.0f}" if observed else "--",
                      "OneSided": f"{100 * sqrt(log(1 / delta) / (2 * n)):.0f}", "ZeroFail": f"{100 * log(1 / delta) / n:.1f}"}
            lines += [f"\\newcommand{{\\Bound{macro(short(model))}{suffix}{key}}}{{{value}}}" for key, value in values.items()]
    return "\n".join(lines) + "\n"


def shingles(text: str) -> set[str]:
    words = text.split()
    return {" ".join(words[i:i + SHINGLE]) for i in range(max(1, len(words) - SHINGLE + 1))}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def request_mix(r: dict) -> dict:
    """One Claude Code run's request characters by source, the tools it called and defined, its ToolSearch calls, and
    the characters of its last request's prompt and tool-result blocks, all and nearly repeated (see input_mix)."""
    mix = {"chars": {"Tools": 0, "Prompt": 0, "Turns": 0, "Results": 0}, "called": set(), "searches": 0, "definitions": {},
           "repeated": 0, "blocks": 0}
    for entry in json.loads((r["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]:
        if entry["type"] == "assistant_tool_call":
            mix["called"].add(entry["content"].get("name"))
            mix["searches"] += entry["content"].get("name") == "ToolSearch"
    requests = sorted((r["folder"] / "raw" / "model").glob("[0-9]*.request.json"))
    for path in requests:
        request = json.loads(path.read_text(encoding="utf-8"))
        mix["definitions"] |= {tool["name"]: len(json.dumps(tool)) for tool in request.get("tools") or []}
        mix["chars"]["Tools"] += len(json.dumps(request.get("tools") or []))
        mix["chars"]["Prompt"] += len(json.dumps(request.get("system") or ""))
        for message in request["messages"]:
            for block in message["content"] if isinstance(message["content"], list) else [{"type": "text", "text": message["content"]}]:
                kind = "Results" if block["type"] == "tool_result" else "Turns" if message["role"] == "assistant" else "Prompt"
                mix["chars"][kind] += len(json.dumps(block, ensure_ascii=False))
    seen = []
    for message in json.loads(requests[-1].read_text(encoding="utf-8"))["messages"]:
        for block in message["content"] if isinstance(message["content"], list) else [{"type": "text", "text": message["content"]}]:
            if message["role"] != "user":
                continue
            text = json.dumps(block.get("content"), ensure_ascii=False) if block["type"] == "tool_result" else block.get("text", "")
            marks = shingles(text)
            mix["blocks"] += len(text)
            mix["repeated"] += len(text) * any(jaccard(marks, earlier) >= 0.8 for earlier in seen)
            seen.append(marks)
    return mix


def input_mix(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Where the base harness's input comes from, per model over all tasks and over each member's (macros such as
    \\MixQwenThreeSevenFlashTools and \\MixQwenThreeSevenFlashFsSevenTwoTools, in percent of the characters of all its runs'
    model requests): tool definitions (Tools), the prompt (the system prompt, the user's prompt, the skill and the
    harness's reminders: Prompt), the model's own earlier turns (Turns) and tool results (Results). Also the share of
    tool-definition characters that belong to tools no run called (Unused, named in UnusedNames), the ToolSearch calls
    per run (Searches), and the share of the prompt and tool-result characters in each run's last request that nearly
    repeat an earlier block of it (Repeated: Jaccard similarity of 8-word shingles of at least 0.8, the similarity
    MinHash estimates; with a few blocks per request it is computed exactly). Reads the requests as Claude Code sends
    them (Anthropic's format)."""
    lines = []
    for model in config.models:
        mixes = {task: [request_mix(r) for r in grouped[task, config.base, model]] for task in config.tasks}
        for suffix, tasks in scopes(config):
            made = [mix for task in tasks for mix in mixes[task]]
            chars = {key: sum(mix["chars"][key] for mix in made) for key in made[0]["chars"]}
            called = set().union(*(mix["called"] for mix in made))
            definitions = {name: size for mix in made for name, size in mix["definitions"].items()}
            total, unused = sum(chars.values()), sorted(set(definitions) - called)
            values = {key: f"{100 * value / total:.0f}" for key, value in chars.items()}
            values |= {"Unused": f"{100 * sum(definitions[name] for name in unused) / sum(definitions.values()):.0f}",
                       "UnusedNames": ", ".join(f"\\texttt{{{name}}}" for name in unused),
                       "Searches": f"{sum(mix['searches'] for mix in made) / len(made):.2f}",
                       "Repeated": f"{100 * sum(mix['repeated'] for mix in made) / sum(mix['blocks'] for mix in made):.1f}",
                       "Runs": len(made), "CharsPerRun": f"{total / len(made) / 1000:.0f}"}
            lines += [f"\\newcommand{{\\Mix{macro(short(model))}{suffix}{key}}}{{{value}}}" for key, value in values.items()]
    return "\n".join(lines) + "\n"


def candidate(reply: str) -> str | None:
    """The answer a reply without an <answer> block may hold elsewhere: inside a tag opened as <answer> but closed as
    something else, else in its last fenced code block, else in its last run of "Label: value" lines."""
    found = re.findall(r"<answer>(.*?)(?:</\w+>|$)", reply, re.S) or re.findall(r"```[^\n]*\n(.*?)```", reply, re.S)
    if found:
        return found[-1].strip()
    groups, current = [], []
    for line in reply.splitlines():
        if re.match(r"^\s*[-*]?\s*\**[A-Za-z][\w ()/.-]{0,40}\**\s*:\s*\S", line):
            current.append(re.sub(r"\*\*|^\s*[-*]\s*", "", line))
        elif current:
            groups, current = [*groups, current], []
    groups += [current] if current else []
    return "\n".join(groups[-1]) if groups else None


def rescued(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Of the base's and the variant's runs that failed only for lacking the <answer> block, per model, how many held a
    right answer elsewhere in the reply (macros such as \\RescueQwenThreeSevenFlashRight): each such answer is put alone in
    the block, in a copy of the run's folder, and judged by the case's own verifier, imported here. This bounds what a
    harness that only enforced the answer format could win back."""
    lines = []
    for model in config.models:
        failed = [r for task in config.tasks for harness in (config.base, config.variant) for r in grouped[task, harness, model]
                  if r["result"]["error"] is None and "has no <answer>" in r["result"]["check"]["reason"]]
        won = 0
        for r in failed:
            transcript = json.loads((r["folder"] / "transcript.json").read_text(encoding="utf-8"))
            last = [entry for entry in transcript["entries"] if entry["type"] == "assistant_message"][-1]
            answer = candidate(last["content"])
            if answer is None:
                continue
            last["content"] = f"<answer>\n{answer}\n</answer>"
            verifiers = ROOT / "tasks" / r["run"]["task"] / "verifiers"
            with tempfile.TemporaryDirectory() as scratch:
                copy = Path(scratch) / "run"
                shutil.copytree(r["folder"], copy, symlinks=True, ignore=shutil.ignore_patterns("raw"))
                (copy / "transcript.json").write_text(json.dumps(transcript), encoding="utf-8")
                for name, module in list(sys.modules.items()):  # each task's verifiers have their own helper modules
                    if str(getattr(module, "__file__", "") or "").startswith(str(ROOT / "tasks")):
                        del sys.modules[name]
                sys.path.insert(0, str(verifiers))
                spec = importlib.util.spec_from_file_location("verifier", verifiers / f"verifier_{r['run']['case']}.py")
                verifier = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(verifier)
                sys.path.remove(str(verifiers))
                won += verifier.check(str(copy))["correct"]
        lines += [f"\\newcommand{{\\Rescue{macro(short(model))}{key}}}{{{value}}}" for key, value in (("Runs", len(failed)), ("Right", won))]
    return "\n".join(lines) + "\n"


def minus(text: str) -> str:
    """Negative numbers set with a minus sign rather than a hyphen: a hyphen that starts a number, not one inside a name."""
    return re.sub(r"(?<![\w-])-(?=\d)", r"\\textminus{}", text)


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    if config.base and config.variant:
        macros, tables = compare(config, grouped)
        macros += bounds(config, grouped) + input_mix(config, grouped) + rescued(config, grouped)
        (HERE / "compare.tex").write_text(minus(tables), encoding="utf-8")
    else:
        macros = ""
    (HERE / "numbers.tex").write_text(minus(numbers(config, grouped) + macros), encoding="utf-8")
    summary, by_task = task0(config, grouped)
    (HERE / "task0.tex").write_text(summary, encoding="utf-8")
    (HERE / "task0_tasks.tex").write_text(by_task, encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, compare.tex, task0.tex, task0_tasks.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
