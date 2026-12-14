"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task) and main_plot.pdf. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import json
import re
import sys
from dataclasses import dataclass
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


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    # The harness comparison (sections 5-8): our variant and the harness it builds on, both among `harnesses`.
    base: str | None = None
    variant: str | None = None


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


def compare(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """The variant against its base, per model over all tasks (macros such as \\CmpQwenThreeSevenFlashInputChange, a
    percent change of the mean, with a 95% bootstrap interval over cases) and per task (compare.tex, one table per model)."""
    lines, parts = [], []
    for model in config.models:
        name = "Cmp" + macro(short(model))
        base = stats([r for task in config.tasks for r in grouped[task, config.base, model]])
        var = stats([r for task in config.tasks for r in grouped[task, config.variant, model]])
        diffs = {"calls": [], "input": [], "cost": []}
        for task in config.tasks:
            for case in plugins.use_cases(task):
                b = [r for r in grouped[task, config.base, model] if r["run"]["case"] == case.id]
                v = [r for r in grouped[task, config.variant, model] if r["run"]["case"] == case.id]
                sb, sv = stats(b), stats(v)
                diffs["calls"].append((sb["calls"], sv["calls"]))
                diffs["input"].append((sb["input"], sv["input"]))
                diffs["cost"].append((sb["cost"] / sb["runs"], sv["cost"] / sv["runs"]))
        values = {"BaseRuns": base["runs"], "BaseRight": base["right"], "VariantRuns": var["runs"], "VariantRight": var["right"],
                  "BaseCalls": f"{base['calls']:.1f}", "VariantCalls": f"{var['calls']:.1f}",
                  "BaseInput": f"{base['input']:,.0f}", "VariantInput": f"{var['input']:,.0f}",
                  "BaseCostPerRun": f"{1000 * base['cost'] / base['runs']:.2f}", "VariantCostPerRun": f"{1000 * var['cost'] / var['runs']:.2f}",
                  "BaseSeconds": f"{base['seconds']:.1f}", "VariantSeconds": f"{var['seconds']:.1f}",
                  "CallsChange": f"{var['calls'] - base['calls']:+.1f}", "InputChange": f"{100 * (var['input'] - base['input']) / base['input']:+.0f}",
                  "CostChange": f"{100 * (var['cost'] / var['runs'] - base['cost'] / base['runs']) / (base['cost'] / base['runs']):+.0f}",
                  "Cases": len(diffs["calls"])}
        for who, harness in (("Base", config.base), ("Variant", config.variant)):
            kinds = outcomes([r for task in config.tasks for r in grouped[task, harness, model]])
            values |= {f"{who}{key}": value for key, value in kinds.items() if key != "Right"}
        for key, fmt, change in (("calls", "{:+.1f}", difference), ("input", "{:+.0f}", percent), ("cost", "{:+.0f}", percent)):
            low, high = interval(diffs[key], change)
            values[f"{key.capitalize()}Low"], values[f"{key.capitalize()}High"] = fmt.format(low), fmt.format(high)
        lines += [f"\\newcommand{{\\{name}{key}}}{{{value}}}" for key, value in values.items()]
        rows = []
        for task in config.tasks:
            b, v = stats(grouped[task, config.base, model]), stats(grouped[task, config.variant, model])
            per_task = {"BaseRight": b["right"], "VariantRight": v["right"], "Runs": b["runs"],
                        "BaseCalls": f"{b['calls']:.1f}", "VariantCalls": f"{v['calls']:.1f}",
                        "InputChange": f"{100 * (v['input'] - b['input']) / b['input']:+.0f}"}
            for who, made in (("Base", grouped[task, config.base, model]), ("Variant", grouped[task, config.variant, model])):
                per_task[f"{who}NoBlock"] = outcomes(made)["NoBlock"]
                per_task[f"{who}MaxCalls"] = max(r["efficiency"]["model_calls"] for r in made)
                per_task[f"{who}MaxInput"] = f"{max(r['efficiency']['tokens']['input'] for r in made):,}"
                kinds = [tool_kinds(r) for r in made]
                per_task[f"{who}Reads"] = f"{mean(k[0] for k in kinds):.1f}"
                per_task[f"{who}Scripts"] = f"{mean(k[1] for k in kinds):.1f}"
            lines += [f"\\newcommand{{\\{name}{macro(task)}{key}}}{{{value}}}" for key, value in per_task.items()]
            rows.append(f"{tex(task)} & {b['right']}/{b['runs']} $\\to$ {v['right']}/{v['runs']} & {b['calls']:.1f} $\\to$ {v['calls']:.1f} & "
                        f"{b['input']:,.0f} $\\to$ {v['input']:,.0f} & {100 * (v['input'] - b['input']) / b['input']:+.0f}\\% & "
                        f"{1000 * b['cost'] / b['runs']:.2f} $\\to$ {1000 * v['cost'] / v['runs']:.2f} \\\\")
        parts += [f"\\paragraph{{{tex(short(model))}: {tex(config.base)} $\\to$ {tex(config.variant)}.}}",
                  "\\begin{center}\\small", "\\begin{tabular}{lccrrc}\\toprule",
                  "Task & Right & Model calls & Input tokens & Change & Cost (\\$/1000 runs) \\\\\\midrule", *rows,
                  "\\bottomrule\\end{tabular}\\end{center}\n"]
    return "\n".join(lines) + "\n", "\n".join(parts)


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    if config.base and config.variant:
        macros, tables = compare(config, grouped)
        (HERE / "compare.tex").write_text(tables, encoding="utf-8")
    else:
        macros = ""
    (HERE / "numbers.tex").write_text(numbers(config, grouped) + macros, encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
