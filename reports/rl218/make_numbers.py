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
    # rl218: the comparison of Sections 5 and 8. The baseline is the strongest reference harness; the variants are ours.
    baseline: str = MISSING
    variants: list[str] = MISSING
    # Reference harnesses plotted beside them in the cost-accuracy figure (their Task 0 runs).
    references: list[str] = MISSING
    # Other reference harnesses shown in the comparison tables beside the baseline (e.g. the strongest on another model).
    rivals: list[str] = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig, harnesses: list[str] | None = None) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one. rl218: a run counts
    only on its harness's current version too (run.harness_version), so a variant's runs before its last change do not."""
    import run as runner  # noqa: PLC0415

    harnesses = harnesses or config.harnesses
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    current = {harness: runner.harness_version(harness) for harness in harnesses}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"] and current.get(run["harness"]) == run["harness_version"]:
            result["folder"] = path.parent
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in harnesses:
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
    """The verifier's reason, or the harness's error; rl218: a provider's error cut to its first line and status, since
    its JSON body (no spaces to break at) runs off the page."""
    error = result["result"]["error"]
    if error is None:
        return result["result"]["check"]["reason"]
    status = re.search(r"answered (\S+ \S+) with (\d+)", error)
    return f"provider error {status.group(2)} on {status.group(1)}" if status else error.split("\n")[0][:160]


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
            values = {
                "Runs": s["runs"],
                "Right": s["right"],
                "Accuracy": f"{100 * s['right'] / s['runs']:.0f}",
                "Input": f"{s['input']:,.0f}",
                "Output": f"{s['output']:,.0f}",
                "Seconds": f"{s['seconds']:.1f}",
                "Cost": f"{s['cost']:.2f}",
            }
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
            # rl218: every failed run is still listed, but grouped by model and reason (the same reason recurs across
            # harnesses and repeats), with the harness and case of each; a case that failed in several repeats shows
            # the count, e.g. 001 (x2).
            reasons: dict[str, dict[str, list[str]]] = {}
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                for r in made:
                    if not right(r):
                        reasons.setdefault(why(r), {}).setdefault(harness, []).append(str(r["run"]["case"]))
            for reason, harnesses in reasons.items():
                cases = "; ".join(f"\\texttt{{{tex(h)}}} " + ", ".join(c if n == 1 else f"{c} ($\\times${n})" for c in sorted(set(cs)) for n in [cs.count(c)]) for h, cs in harnesses.items())
                # A reason may quote a CSV line, with no space to break at: allow a break after each comma.
                text = tex(reason).replace(",", ",\\allowbreak{}")
                failures.append(f"\\item {tex(short(model))}: {text} --- {cases}.")
        parts += [
            # rl218: keep the task's heading on the page of its table.
            "\\needspace{16\\baselineskip}",
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\noindent Failures" + (":\n\\begin{itemize}\\small\n" + "\n".join(failures) + "\n\\end{itemize}\n" if failures else ": none.\n"),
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


# ---- rl218: the comparison of Sections 5, 7 and 8 -------------------------------------------------------------------


def by_case(results: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """The runs of each (task, case), oldest first, so the k-th of a case is its k-th repeat."""
    cases: dict[tuple[str, str], list[dict]] = {}
    for r in sorted(results, key=lambda r: r["run"]["started_at"]):
        cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r)
    return cases


def summary(results: list[dict]) -> dict[str, float]:
    """Accuracy, mean cost, tokens, calls and latency per run; the accuracy of each repeat (k-th run of every case)."""
    cases = by_case(results)
    depth = min(len(made) for made in cases.values())
    repeats = [100 * mean(right(made[k]) for made in cases.values()) for k in range(depth)]
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "accuracy": 100 * mean(map(right, results)),
        "cost": 1000 * mean(r["efficiency"]["cost_usd"] for r in results),
        "input": mean(t["input"] for t in tokens),
        "cached": mean(t["cached_input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "reasoning": mean(t.get("reasoning") or 0 for t in tokens),
        "calls": mean(r["efficiency"]["model_calls"] for r in results),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "rep_min": min(repeats),
        "rep_max": max(repeats),
        "errors": sum(r["result"]["error"] is not None for r in results),
    }


def paired(base: list[dict], other: list[dict], draws: int = 4000) -> dict[str, float]:
    """The variant against the baseline on the same cases: the change in accuracy (points) and in mean cost per run (%),
    each with a 95% bootstrap interval from resampling the cases (seed 580)."""
    import random  # noqa: PLC0415

    b, o = by_case(base), by_case(other)
    keys = sorted(set(b) & set(o))
    acc = [(mean(map(right, b[k])), mean(map(right, o[k]))) for k in keys]
    cost = [(mean(r["efficiency"]["cost_usd"] for r in b[k]), mean(r["efficiency"]["cost_usd"] for r in o[k])) for k in keys]

    def stat(index: list[int]) -> tuple[float, float]:
        da = 100 * mean(acc[i][1] - acc[i][0] for i in index)
        dc = 100 * (sum(cost[i][1] for i in index) / sum(cost[i][0] for i in index) - 1)
        return da, dc

    rng = random.Random(580)
    samples = [stat([rng.randrange(len(keys)) for _ in keys]) for _ in range(draws)]
    point = stat(list(range(len(keys))))

    def interval(j: int) -> tuple[float, float]:
        values = sorted(s[j] for s in samples)
        return values[int(0.025 * draws)], values[int(0.975 * draws) - 1]

    (alo, ahi), (clo, chi) = interval(0), interval(1)
    return {"acc": point[0], "acc_lo": alo, "acc_hi": ahi, "cost": point[1], "cost_lo": clo, "cost_hi": chi}


def signed(x: float, digits: int = 0) -> str:
    return f"{x:+.{digits}f}".replace("-", "$-$")


def compared(config: ReportConfig) -> list[str]:
    return list(dict.fromkeys([config.baseline, *config.rivals, *config.variants]))


def tag(model: str) -> str:
    """A model's short name in macros: its first word, deepseek or gpt."""
    return short(model).split("-")[0]


def prices(model: str) -> dict[str, float]:
    """The model's prices per million tokens, from benchmark/config.yaml."""
    from omegaconf import OmegaConf  # noqa: PLC0415

    loaded = OmegaConf.to_container(OmegaConf.load(ROOT / "benchmark/config.yaml"))
    entry = next(value for key, value in loaded.items() if key.split(" ")[0] == "models")[model]
    return next(value for key, value in entry.items() if key.startswith("prices"))


def anatomy(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Where the baseline's money goes on each model, over its runs on every task: the shares of its cost paid for
    output, uncached and cached input; reasoning's share of the output; the input served from cache; and the
    correlation of model calls with input tokens across its runs. E.g. \\DeepseekBaseOutputShare."""
    lines = []
    for model in config.models:
        p = prices(model)
        made = [r for t in config.tasks for r in grouped[t, config.baseline, model]]
        tok = [r["efficiency"]["tokens"] for r in made]
        cached = sum(t["cached_input"] for t in tok)
        fresh = sum(t["input"] - t["cached_input"] for t in tok)
        out = sum(t["output"] for t in tok)
        reasoning = sum(t.get("reasoning") or 0 for t in tok)
        money = {"output": out * p["output"], "fresh": fresh * p["input"], "cached": cached * p["cached_input"]}
        whole = sum(money.values())
        calls = [r["efficiency"]["model_calls"] for r in made]
        inputs = [t["input"] for t in tok]
        mc, mi = mean(calls), mean(inputs)
        cov = sum((c - mc) * (i - mi) for c, i in zip(calls, inputs, strict=True))
        corr = cov / (sum((c - mc) ** 2 for c in calls) * sum((i - mi) ** 2 for i in inputs)) ** 0.5
        values = {
            "OutputShare": f"{100 * money['output'] / whole:.0f}",
            "FreshShare": f"{100 * money['fresh'] / whole:.0f}",
            "CachedShare": f"{100 * money['cached'] / whole:.0f}",
            "ReasoningShare": f"{100 * reasoning / out:.0f}",
            # Reasoning is billed as output: the share of the whole cost that is reasoning.
            "ReasoningCostShare": f"{100 * reasoning * p['output'] / whole:.0f}",
            # The share of the cost that is input (cached or not), all of which scales with the calls made.
            "InputShare": f"{100 * (money['fresh'] + money['cached']) / whole:.0f}",
            "CacheHit": f"{100 * cached / (cached + fresh):.0f}",
            "CallsInputCorr": f"{corr:.2f}",
            "Runs": len(made),
        }
        lines += [f"\\newcommand{{\\{macro(tag(model), 'Base', key)}}}{{{value}}}" for key, value in values.items()]
        for harness in config.references:
            s = summary([r for t in config.tasks for r in grouped[t, harness, model]])
            values = {"Accuracy": f"{s['accuracy']:.0f}", "Right": s["right"], "Runs": s["runs"], "Cost": f"{s['cost']:.2f}", "Errors": s["errors"]}
            lines += [f"\\newcommand{{\\{macro(harness, tag(model), 'Ref', key)}}}{{{value}}}" for key, value in values.items()]
    return "\n".join(lines) + "\n"


def comparison(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """compare.tex: for each model, a table per task and one over all tasks, the baseline then each variant; and the
    macros of every comparison number: over all tasks, e.g. \\PiTerseDeepseekCmpCostDelta; on one task, e.g.
    \\PiTerseDeepseekRunSplitsAccuracy."""
    macros, parts = [], []
    for model in config.models:
        m = short(model)
        parts += [f"\\subsection*{{{tex(m)}}}"]
        for scope in [*config.tasks, "all tasks"]:
            tasks = config.tasks if scope == "all tasks" else [scope]
            base = [r for t in tasks for r in grouped[t, config.baseline, model]]
            rows = []
            for harness in compared(config):
                made = [r for t in tasks for r in grouped[t, harness, model]]
                s = summary(made)
                d = paired(base, made) if harness != config.baseline else None
                delta = "---" if d is None else f"{signed(d['acc'])} [{signed(d['acc_lo'])}, {signed(d['acc_hi'])}]"
                cdelta = "---" if d is None else f"{signed(d['cost'])}\\% [{signed(d['cost_lo'])}, {signed(d['cost_hi'])}]"
                rows.append(
                    f"{tex(harness)} & {s['right']}/{s['runs']} & {s['accuracy']:.1f} & {s['rep_min']:.0f}--{s['rep_max']:.0f} & {delta} & "
                    f"{s['cost']:.2f} & {cdelta} & {s['output'] / 1000:.1f} & {s['input'] / 1000:.1f} & {s['calls']:.1f} & {s['seconds']:.0f} \\\\"
                )
                name = macro(harness, tag(model), "Cmp" if scope == "all tasks" else scope)
                values = {
                    "Accuracy": f"{s['accuracy']:.1f}",
                    "Right": s["right"],
                    "Runs": s["runs"],
                    "Cost": f"{s['cost']:.2f}",
                    "Output": f"{s['output']:,.0f}",
                    "Input": f"{s['input']:,.0f}",
                    "Calls": f"{s['calls']:.1f}",
                    "Seconds": f"{s['seconds']:.0f}",
                    "RepMin": f"{s['rep_min']:.0f}",
                    "RepMax": f"{s['rep_max']:.0f}",
                    "Errors": s["errors"],
                }
                if d is not None:
                    values |= {
                        "AccDelta": signed(d["acc"], 1),
                        "AccLo": signed(d["acc_lo"], 1),
                        "AccHi": signed(d["acc_hi"], 1),
                        "CostDelta": signed(d["cost"]),
                        "CostLo": signed(d["cost_lo"]),
                        "CostHi": signed(d["cost_hi"]),
                    }
                macros += [f"\\newcommand{{\\{name}{key}}}{{{value}}}" for key, value in values.items()]
            parts += [
                f"\\paragraph{{{tex(scope)}.}}",
                "\\begin{center}\\scriptsize\\setlength{\\tabcolsep}{3pt}",
                "\\begin{tabular}{lrrcllrlrrrr}\\toprule",
                "Harness & Right & Acc.\\,\\% & Repeats & $\\Delta$Acc.\\ (pts) & m\\$/run & $\\Delta$Cost & Out (k) & In (k) & Calls & s \\\\\\midrule",
                *rows,
                "\\bottomrule\\end{tabular}\\end{center}",
            ]
    return "\n".join(parts) + "\n", "\n".join(macros) + "\n"


def versus(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Each variant against each rival on the same cases, over all tasks, paired as against the baseline: e.g.
    \\PiOnepassDeepseekVsDshAccDelta, \\PiOnepassGptVsDshCostLo."""
    lines = []
    for model in config.models:
        for rival in config.rivals:
            base = [r for t in config.tasks for r in grouped[t, rival, model]]
            for variant in config.variants:
                d = paired(base, [r for t in config.tasks for r in grouped[t, variant, model]])
                name = macro(variant, tag(model), "Vs", rival)
                values = {
                    "AccDelta": signed(d["acc"], 1),
                    "AccLo": signed(d["acc_lo"], 1),
                    "AccHi": signed(d["acc_hi"], 1),
                    "CostDelta": signed(d["cost"]),
                    "CostLo": signed(d["cost_lo"]),
                    "CostHi": signed(d["cost_hi"]),
                }
                lines += [f"\\newcommand{{\\{name}{key}}}{{{value}}}" for key, value in values.items()]
    return "\n".join(lines) + "\n"


def pareto(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """pareto.pdf: accuracy against mean cost per run over all tasks, a panel per model: the reference harnesses (their
    Task 0 runs) in grey, the baseline and the variants in colour."""
    fig, axes = plt.subplots(1, len(config.models), figsize=(4.2 * len(config.models), 3.6))
    for ax, model in zip(axes if len(config.models) > 1 else [axes], config.models, strict=True):
        for harness in dict.fromkeys([*config.references, *compared(config)]):
            s = summary([r for t in config.tasks for r in grouped[t, harness, model]])
            ours = harness in compared(config)
            ax.scatter(s["cost"], s["accuracy"], color=None if ours else "grey", s=40 if ours else 25, zorder=3)
            ax.annotate(harness, (s["cost"], s["accuracy"]), fontsize=7, xytext=(4, 2), textcoords="offset points")
        ax.set_xlabel("Mean cost per run (milli-USD)")
        ax.set_ylabel("Runs right (%)")
        ax.set_title(short(model), fontsize=9)
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "pareto.pdf")


LOOK = re.compile(r"\b(cat|head|tail|grep|sed|less|wc|ls|jq|awk|find|file)\b")


def kind(call: dict) -> str:
    """What one tool call of a run does: read the skill, look at an input, run a script, write a file, or sketch."""
    name, args = call.get("name", ""), json.dumps(call.get("arguments", {}))
    if "sketch" in name:
        return "Sketch"
    if "SKILL.md" in args and "python" not in args:
        return "Skill"
    if name in ("write", "edit"):
        return "Write"
    if "python" in args:
        return "Script"
    if name in ("read", "ls", "grep", "find") or LOOK.search(args):
        return "Look"
    return "Other"


def toolmix(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """The mean tool calls per run of each kind (kind()), for the baseline and the variants on each model, over all
    tasks and on each task, from each run's transcript.json: e.g. \\PiSketchDeepseekLooks, \\PiDeepseekTimesheetInvoiceLooks."""
    lines = []
    for model in config.models:
        for harness in compared(config):
            for scope in [*config.tasks, None]:
                made = [r for t in ([scope] if scope else config.tasks) for r in grouped[t, harness, model]]
                counts = dict.fromkeys(["Skill", "Look", "Script", "Write", "Sketch", "Other"], 0)
                # Tool output that repeats, character for character, an earlier tool output of the same run: what a
                # deduplicating context (Bloom filter, MinHash) could at most remove.
                repeated = total = 0
                for r in made:
                    entries = json.loads((r["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
                    seen = set()
                    for e in entries:
                        if e["type"] == "assistant_tool_call" and isinstance(e["content"], dict):
                            counts[kind(e["content"])] += 1
                        elif e["type"] == "tool_result":
                            text = e["content"] if isinstance(e["content"], str) else json.dumps(e["content"])
                            total += len(text)
                            repeated += len(text) if text in seen else 0
                            seen.add(text)
                name = macro(harness, tag(model), scope or "")
                lines += [f"\\newcommand{{\\{name}{k}s}}{{{v / len(made):.1f}}}" for k, v in counts.items()]
                lines.append(f"\\newcommand{{\\{name}RepeatedOutput}}{{{100 * repeated / max(total, 1):.1f}}}")
                # Runs that failed for want of the skill's <answer> block.
                bare = sum(r["result"]["error"] is None and "no <answer>" in (r["result"]["check"] or {}).get("reason", "") for r in made)
                lines.append(f"\\newcommand{{\\{name}NoAnswer}}{{{bare}}}")
    return "\n".join(lines) + "\n"


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    figure(config, grouped)
    every = list(dict.fromkeys([*config.harnesses, *compared(config)]))
    whole = runs(config, every)
    tables, macros = comparison(config, whole)
    (HERE / "compare.tex").write_text(tables, encoding="utf-8")
    with (HERE / "numbers.tex").open("a", encoding="utf-8") as out:
        out.write(macros + versus(config, whole) + anatomy(config, whole) + toolmix(config, whole))
    pareto(config, whole)
    print(f"wrote numbers.tex, task0.tex, compare.tex, main_plot.pdf and pareto.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
