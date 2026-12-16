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


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def breakable(reason: str, limit: int = 160) -> str:
    """A failure's reason for the table's text (this report's addition): cut to its first ``limit`` characters (a
    provider error carries its whole JSON body), with a line break allowed every 20 characters of a long word."""
    if len(reason) > limit:
        reason = reason[:limit].rstrip() + " ..."
    reason = reason.replace("\\", "\x00")  # a literal backslash (e.g. "\n" in quoted output), set as \textbackslash
    words = [tex(w[i:i + 20]).replace("\x00", r"\textbackslash{}") for w in reason.split(" ") for i in range(0, max(len(w), 1), 20)]
    out, i = [], 0
    for w in reason.split(" "):
        n = max(1, -(-len(w) // 20))
        out.append(r"\allowbreak{}".join(words[i:i + n]))
        i += n
    return " ".join(out)


def failure_key(reason: str) -> str:
    """What failures are grouped by: the reason, with a provider error's varying body cut to its status code."""
    reason = reason.strip().rstrip(".")
    if m := re.search(r"OpenRouter (?:answered )?POST \S+ (?:with|returned) (?:HTTP )?(\d+)", reason):
        return f"provider error {m.group(1)}"
    return reason


def failure_text(reason: str) -> str:
    """A failure's reason as the list shows it: a provider error as its status code and the provider's message."""
    reason = reason.strip().rstrip(".")
    if (key := failure_key(reason)).startswith("provider error"):
        code = key.split()[-1]
        message = re.search(r'"message":\s*"([^"]+)"', reason)
        detail = message.group(1) if message else reason.split(")", 1)[-1].strip(" .") if "(" in reason else ""
        limited = " (rate limited)" if code == "429" else ""
        return f"OpenRouter returned HTTP {code}{limited}" + (f": {detail}" if detail and code != "429" else "")
    return reason


def failure_list(failures: list[tuple[str, str, str, str]], harnesses: list[str]) -> str:
    """The failed runs, (model, harness, case, reason), as one list item per model and reason (this report's addition):
    the reason once, then the harnesses and cases that failed with it, largest group first."""
    if not failures:
        return "\\noindent Failures: none.\n"
    groups: dict[tuple[str, str], list[tuple[str, str, str, str]]] = {}
    for failure in failures:
        groups.setdefault((failure[0], failure_key(failure[3])), []).append(failure)
    items = []
    for (model, _), made in sorted(groups.items(), key=lambda g: -len(g[1])):
        where = "; ".join(f"{tex(h)} " + ", ".join(sorted(c for _, hh, c, _ in made if hh == h)) for h in harnesses if any(hh == h for _, hh, _, _ in made))
        count = f"{len(made)} runs" if len(made) > 1 else "1 run"
        items.append(f"\\item {tex(short(model))}, {count} ({where}): {breakable(failure_text(made[0][3]))}.")
    total = len(failures)
    return "\n".join([f"\\noindent Failures ({total} run{'s' if total > 1 else ''}), grouped by reason:", "\\begin{itemize}\\setlength\\itemsep{0pt}\\small", *items, "\\end{itemize}\n"])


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
    # For each model over every task and harness (this report's addition): runs, runs right, and its failed runs by
    # kind, e.g. \QwenThreeSevenFlashNoAnswer.
    for model in config.models:
        made = [r for (_, _, m), rs in grouped.items() if m == model for r in rs]
        kinds = {"NoAnswer": 0, "TimedOut": 0, "ProviderError": 0, "WrongAnswer": 0}
        for r in made:
            if not right(r):
                reason = why(r)
                kinds["NoAnswer" if reason.startswith("the final reply has no") else "TimedOut" if reason.startswith("timed out")
                      else "ProviderError" if reason.startswith("OpenRouter answered") else "WrongAnswer"] += 1
        values = {"Runs": len(made), "Right": sum(map(right, made)), "Failed": len(made) - sum(map(right, made)), **kinds}
        lines += [f"\\newcommand{{\\{macro(short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    # Each task's difficulty as the announcement measures it: Codex's mean tool calls per run on the first model.
    if "codex" in config.harnesses:
        for task in config.tasks:
            calls = mean(r["efficiency"]["tool_calls"] for r in grouped[task, "codex", config.models[0]])
            lines.append(f"\\newcommand{{\\{macro(task, 'CodexToolCalls')}}}{{{calls:.1f}}}")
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
                failures += [(model, harness, r["run"]["case"], why(r)) for r in made if not right(r)]
        parts += [
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
            failure_list(failures, config.harnesses),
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
    top.legend(fontsize=8, ncol=len(config.harnesses), frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.08))
    top.set_title(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
