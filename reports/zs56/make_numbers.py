"""The report's numbers, Task 0 tables, comparison tables, prompts and figures, from the current runs in outputs/.

    uv run --with matplotlib reports/zs56/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task), comparison.tex (the baseline against the harness built
on it, per model and task), prompts.tex (the prompts of the cases whose verifiers the author wrote), main_plot.pdf and
comparison_plot.pdf. A run counts when it is of its task's current code and the benchmark's current version, as in
./run.sh view, and, for a harness named in ``versions``, of that release. Every case of every task needs at least one
such run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an
error (a 429 from the provider, say) is a failure, with its error as the reason.

This copy extends the course template (announcement/report-template/make_numbers.py) with ``versions``, the comparison,
the earlier release, the smoke tests and the prompts; its Task 0 tables and main figure are the template's.
"""

import json
import re
import sys
from dataclasses import dataclass, field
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
# What a transcript holds when a run's harness sent a turn of its own (hermes-lean's answer check), and when a script's
# web request found no DNS (Hermes's execute_code without the sandbox's proxy).
INJECTED = '"injected_user_message_by_harness"'
NO_DNS = "nodename nor servname"
SKILL_VIEW = '"name": "skill_view"'


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    # <harness>@<release>: the release counted for that harness.
    versions: list[str] = field(default_factory=list)
    baseline: str = MISSING
    harness: str = MISSING
    # <harness>@<release>: an earlier release, reported apart.
    earlier: list[str] = field(default_factory=list)
    smoke_models: list[str] = field(default_factory=list)
    smoke_harness: str = "codex"
    # <task>:<first>-<last>: the cases whose verifiers the author wrote.
    own_cases: list[str] = field(default_factory=list)


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def name(config: ReportConfig, harness: str) -> str:
    """A harness's name for a table, in bold for the report's own harness."""
    return f"\\textbf{{{tex(harness)}}}" if harness == config.harness else tex(harness)


def short(model: str) -> str:
    return model.split("/")[-1]


def load() -> list[dict]:
    """Every run of the current benchmark version, its folder kept as ``_dir``."""
    version = plugins.benchmark_version()
    results = []
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        if result["run"]["benchmark_version"] == version:
            results.append({**result, "_dir": path.parent})
    return results


def pairs(entries: list[str], sep: str) -> dict[str, str]:
    return dict(entry.split(sep, 1) for entry in entries)


def runs(config: ReportConfig, results: list[dict], harnesses: list[str], models: list[str], versions: dict[str, str]) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs (of the release ``versions`` names, for a harness it names), failing
    unless every case of the task has one."""
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for result in results:
        run = result["run"]
        if hashes.get(run["task"]) == run["task_code_hash"] and versions.get(run["harness"], run["harness_version"]) == run["harness_version"]:
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in harnesses:
            for model in models:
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


def cause(result: dict) -> str:
    """The failure's cause in a few words, in TeX: the verifier's reason shortened, or the harness's error."""
    if result["result"]["error"] is not None:
        return "harness error: " + tex(result["result"]["error"].splitlines()[0][:80])
    reason = result["result"]["check"]["reason"].rstrip(".")
    if "answer>" in reason:
        return "no \\texttt{\\textless{}answer\\textgreater{}} block in the final reply"
    if m := re.fullmatch(r"got '(.*)', expected '(.*)'", reason) or re.fullmatch(r"'(.*)' should be '(.*)'", reason):
        got, expected = (re.sub(r"^\w+: ", "", x) for x in (m[1], m[2]))
        return f"wrong answer: {tex(got)}, expected {tex(expected)}"
    if m := re.search(r" (rejects|allows) '(.*)', which the format", reason):
        return f"pattern too {'narrow' if m[1] == 'rejects' else 'broad'}: {m[1]} \\texttt{{{tex(m[2])}}}"
    if m := re.search(r"\] leave (.*)", reason):
        worst = max(abs(float(x)) for x in re.findall(r"[+-][0-9.]+", m[1]))
        return f"payments leave balances off by up to {worst:.2f}"
    return tex(reason)


def cases(numbers: list[str]) -> str:
    """Case numbers in order, a repeated case once with its count."""
    return ", ".join(f"{c} ($\\times${numbers.count(c)})" if numbers.count(c) > 1 else c for c in sorted(set(numbers)))


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, mean tokens, calls and seconds per run, and total and mean cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "errors": sum(r["result"]["error"] is not None for r in results),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "reasoning": mean(t.get("reasoning") or 0 for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "model_calls": mean(r["efficiency"]["model_calls"] for r in results),
        "tool_calls": mean(r["efficiency"]["tool_calls"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
        "cost_per_run": mean(r["efficiency"]["cost_usd"] for r in results),
    }


def repeats(results: list[dict]) -> list[list[dict]]:
    """The runs by repeat: repeat i holds each case's i-th run by start time."""
    by_case: dict[str, list[dict]] = {}
    for r in sorted(results, key=lambda r: r["run"]["started_at"]):
        by_case.setdefault(r["run"]["case"], []).append(r)
    return [[made[i] for made in by_case.values() if len(made) > i] for i in range(max(map(len, by_case.values())))]


def transcript(result: dict) -> str:
    path = result["_dir"] / "transcript.json"
    return path.read_text(encoding="utf-8") if path.exists() else ""


def change(new: float, old: float) -> str:
    """The relative change from old to new, in percent, signed."""
    return f"{100 * (new - old) / old:+.0f}".replace("-", "$-$")


def setup(result: dict) -> dict[str, int]:
    """The tools a run offered (and their schemas' characters) and its system prompt's characters, from its transcript."""
    entries = json.loads(transcript(result))["entries"]
    tools = next(e["content"] for e in entries if e["type"] == "tool_definitions")
    tools = json.loads(tools) if isinstance(tools, str) else tools
    prompt = next(e["content"] for e in entries if e["type"] == "system_prompt_modified_by_harness")
    return {"tools": len(tools), "schema": sum(len(json.dumps(t)) for t in tools), "prompt": len(prompt)}


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> list[str]:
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
    return lines


def define(name: str, value: object) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}"


def comparison_numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], results: list[dict]) -> list[str]:
    """The comparison's macros, all prefixed Cmp: per model, each side's totals over the tasks and per task (right,
    calls, tokens, seconds, cost per run, its spread over repeats), the changes from the baseline, how often the
    harness's answer check fired and how many runs met no DNS; its prompt and tools; the earlier release's totals; the
    smoke tests; and the Codex difficulty of each task (the handoff's step 2)."""
    lines = []
    sides = (config.baseline, config.harness)
    for model in config.models:
        m = short(model)
        for task in [None, *config.tasks]:
            names = config.tasks if task is None else [task]
            got = {side: stats([r for t in names for r in grouped[t, side, model]]) for side in sides}
            for side in sides:
                s, key = got[side], macro("cmp", side, m, task or "all")
                values = {"Right": s["right"], "Runs": s["runs"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "ModelCalls": f"{s['model_calls']:.2f}",
                          "ToolCalls": f"{s['tool_calls']:.2f}", "Input": f"{s['input']:,.0f}", "Cached": f"{s['cached']:,.0f}", "Output": f"{s['output']:,.0f}",
                          "Reasoning": f"{s['reasoning']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "CostPerRun": f"{s['cost_per_run']:.5f}", "Cost": f"{s['cost']:.3f}"}
                if task is not None:
                    by = [mean(r["efficiency"]["cost_usd"] for r in group) for group in repeats(grouped[task, side, model])]
                    values["CostSpread"] = f"{pstdev(by):.5f}"
                lines += [define(key + name, value) for name, value in values.items()]
            old, new = got[config.baseline], got[config.harness]
            key = macro("cmp", m, task or "all")
            lines += [define(key + name, change(new[stat], old[stat])) for name, stat in
                      (("CostChange", "cost_per_run"), ("InputChange", "input"), ("ModelCallsChange", "model_calls"), ("ToolCallsChange", "tool_calls"),
                       ("SecondsChange", "seconds"), ("OutputChange", "output"))]
            lines.append(define(key + "RightChange", f"{new['right'] - old['right']:+d}"))
        made = [r for t in config.tasks for r in grouped[t, config.harness, model]]
        lines.append(define(macro("cmp", m, "rechecks"), sum(INJECTED in transcript(r) for r in made)))
        for side in sides:
            done = [r for t in config.tasks for r in grouped[t, side, model]]
            lines.append(define(macro("cmp", side, m, "no dns runs"), sum(NO_DNS in transcript(r) for r in done)))
            lines.append(define(macro("cmp", side, m, "skill view share"), f"{100 * mean(SKILL_VIEW in transcript(r) for r in done):.0f}"))
        # The (task, repeat) pairs where the harness's mean cost per run is below the baseline's.
        both = [(t, i) for t in config.tasks for i in range(3)]
        cheaper = sum(mean(r["efficiency"]["cost_usd"] for r in repeats(grouped[t, config.harness, model])[i]) <
                      mean(r["efficiency"]["cost_usd"] for r in repeats(grouped[t, config.baseline, model])[i]) for t, i in both)
        lines += [define(macro("cmp", m, "cheaper pairs"), cheaper), define(macro("cmp", m, "pairs"), len(both))]
    first = config.models[0]
    for side in sides:
        s = setup(grouped[config.tasks[2], side, first][0])
        lines += [define(macro("cmp", side, "tools"), s["tools"]), define(macro("cmp", side, "schema"), f"{s['schema']:,}"),
                  define(macro("cmp", side, "prompt"), f"{s['prompt']:,}")]
    if config.earlier:
        for harness, release in pairs(config.earlier, "@").items():
            for model in config.models:
                got = [r for r in results if r["run"]["harness"] == harness and r["run"]["harness_version"] == release and r["run"]["model"] == model
                       and r["run"]["task"] in config.tasks and r["run"]["task_code_hash"] == plugins.task_code_hash(r["run"]["task"])]
                if got:
                    s, key = stats(got), macro("earlier", harness, short(model))
                    lines += [define(key + "Right", s["right"]), define(key + "Runs", s["runs"]), define(key + "CostPerRun", f"{s['cost_per_run']:.5f}")]
                    for task in config.tasks:
                        t = [r for r in got if r["run"]["task"] == task]
                        lines.append(define(macro("earlier", harness, short(model), task, "right"), f"{sum(map(right, t))}/{len(t)}"))
    if config.smoke_models:
        smoke = runs(config, results, [config.smoke_harness], config.smoke_models, {})
        for model in config.smoke_models:
            s, key = stats([r for t in config.tasks for r in smoke[t, config.smoke_harness, model]]), macro("smoke", short(model))
            lines += [define(key + "Right", s["right"]), define(key + "Runs", s["runs"]), define(key + "Errors", s["errors"]),
                      define(key + "Wrong", s["runs"] - s["right"] - s["errors"]), define(key + "ToolCalls", f"{s['tool_calls']:.1f}"), define(key + "Cost", f"{s['cost']:.2f}")]
        lines.append(define("SmokeCost", f"{sum(r['efficiency']['cost_usd'] for made in smoke.values() for r in made):.2f}"))
    for task in config.tasks:
        lines.append(define(macro("difficulty", task), f"{stats(grouped[task, 'codex', first])['tool_calls']:.1f}"))
    return lines


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then a table of the failed runs, one row per model, harness and cause with the cases it hit."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for model in config.models:
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model))} & {name(config, harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                causes: dict[str, list[str]] = {}
                for r in made:
                    if not right(r):
                        causes.setdefault(cause(r), []).append(str(r["run"]["case"]))
                failures += [f"{tex(short(model))} & {name(config, harness)} & {cause_} & {cases(numbers)} \\\\" for cause_, numbers in causes.items()]
        parts += [
            # The heading and its table in one box, so a page never ends between them.
            "\\bigskip\\noindent\\begin{minipage}{\\linewidth}",
            f"\\textbf{{{tex(task)}.}}\\par\\medskip",
            "\\centering\\small\\setlength{\\tabcolsep}{5pt}",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}",
            "\\end{minipage}",
            *(["\\begin{center}\\footnotesize", "\\begin{tabular}{ll>{\\raggedright\\arraybackslash}p{0.36\\linewidth}>{\\raggedright\\arraybackslash}p{0.16\\linewidth}}\\toprule",
                "\\multicolumn{4}{l}{\\textit{Failed runs}} \\\\", "Model & Harness & Cause & Cases \\\\\\midrule", *failures,
                "\\bottomrule\\end{tabular}\\end{center}"] if failures else ["\\noindent No failed runs.\n"]),
        ]
    return "\n".join(parts)


def comparison(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per model: a row per task and side with runs right, mean model calls, input and output tokens,
    seconds and cost per run, then the cost per run in each repeat and their standard deviation."""
    parts = []
    for model in config.models:
        rows = []
        for task in [*config.tasks, None]:
            for side in (config.baseline, config.harness):
                made = [r for t in ([task] if task else config.tasks) for r in grouped[t, side, model]]
                s = stats(made)
                spread = ""
                if task:
                    by = [mean(r["efficiency"]["cost_usd"] for r in group) for group in repeats(made)]
                    spread = " / ".join(f"{1000 * x:.2f}" for x in by) + f" ({1000 * pstdev(by):.2f})"
                label = tex(task) if task else "\\textbf{all}"
                rows.append(f"{label if side == config.baseline else ''} & {name(config, side)} & {s['right']}/{s['runs']} & {s['model_calls']:.2f} & {s['input']:,.0f} & "
                            f"{s['output']:,.0f} & {s['seconds']:.1f} & {1000 * s['cost_per_run']:.2f} & {spread} \\\\")
            rows.append("\\midrule" if task else "")
        parts += [
            f"\\paragraph{{{tex(short(model))}.}}",
            "\\begin{center}\\scriptsize\\setlength{\\tabcolsep}{3.5pt}",
            "\\begin{tabular}{llcrrrrrl}\\toprule",
            "Task & Harness & Right & Calls & Input & Output & s & m\\$/run & m\\$/run by repeat (sd) \\\\\\midrule",
            *[row for row in rows if row],
            "\\bottomrule\\end{tabular}\\end{center}\n",
        ]
    return "\n".join(parts)


def prompts(config: ReportConfig) -> str:
    """The prompt of each case whose verifier the author wrote, by task."""
    parts = []
    for task, span in pairs(config.own_cases, ":").items():
        first, last = map(int, span.split("-"))
        parts.append(f"\\paragraph{{{tex(task)}.}}")
        parts += [f"\\noindent\\textbf{{{case.id}.}} {tex(case.prompt)}\n" for case in plugins.use_cases(task) if first <= int(case.id) <= last]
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


def comparison_figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """Per model, the baseline's and the harness's mean cost per run by task, with the standard deviation over repeats
    of the repeats' means as error bars, and the share of runs right above each bar."""
    fig, axes = plt.subplots(1, len(config.models), figsize=(7, 3.2))
    for ax, model in zip(axes, config.models, strict=True):
        for i, side in enumerate((config.baseline, config.harness)):
            xs = [t + (i - 0.5) * 0.38 for t in range(len(config.tasks))]
            by = [[mean(r["efficiency"]["cost_usd"] for r in group) for group in repeats(grouped[task, side, model])] for task in config.tasks]
            bars = ax.bar(xs, [1000 * mean(b) for b in by], 0.38, yerr=[1000 * pstdev(b) for b in by], capsize=2, label=side)
            for bar, task in zip(bars, config.tasks, strict=True):
                s = stats(grouped[task, side, model])
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{s['right']}/{s['runs']}", ha="center", va="bottom", fontsize=5.5)
        ax.set_xticks(range(len(config.tasks)), config.tasks, rotation=25, ha="right", fontsize=7)
        ax.set_title(short(model), fontsize=8)
        ax.tick_params(axis="y", labelsize=7)
    axes[0].set_ylabel("Cost per run (m$)", fontsize=8)
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(HERE / "comparison_plot.pdf")


def main(config: ReportConfig) -> None:
    results = load()
    grouped = runs(config, results, config.harnesses, config.models, pairs(config.versions, "@"))
    lines = numbers(config, grouped) + comparison_numbers(config, grouped, results)
    (HERE / "numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    (HERE / "comparison.tex").write_text(comparison(config, grouped), encoding="utf-8")
    (HERE / "prompts.tex").write_text(prompts(config), encoding="utf-8")
    figure(config, grouped)
    comparison_figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, comparison.tex, prompts.tex, main_plot.pdf and comparison_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
