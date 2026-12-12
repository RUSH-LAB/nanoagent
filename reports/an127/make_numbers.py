"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task) and main_plot.pdf. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import difflib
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
    # Section 8's comparison, on the first model: our harness and the harness it builds on.
    baseline: str = MISSING
    ours: str = MISSING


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
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in config.harnesses:
            # Our harness is compared on the first model only (section 8); Task 0's other models run the reference harnesses.
            for model in config.models if harness != config.ours else config.models[:1]:
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    if not (made := found.get((task, case.id, harness, model))):
                        raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                    grouped[task, harness, model] += made
    return grouped


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    """The verifier's reason or the harness's error, shortened to one line: a provider's raw error body is long."""
    error = result["result"]["error"]
    if error is None:
        text = result["result"]["check"]["reason"]
    elif "429" in error:
        text = "HTTP 429: the provider (" + (re.search(r'"provider_name":"([^"]+)"', error) or ["", "OpenRouter"])[1] + ") rate-limited the model"
    elif "timed out" in error:
        text = "the harness timed out"
    elif "ConnectionResetError" in error:
        text = "the connection to the provider was reset"
    else:
        text = error
    return text if len(text) <= 160 else text[:157] + "..."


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
        "calls": mean(r["efficiency"]["model_calls"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; then \\TotalRuns and \\TotalCost of every run counted."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            if (config.tasks[0], harness, model) not in grouped:
                continue
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            made = [r for task in config.tasks for r in grouped[task, harness, model]]
            errors = [r["result"]["error"] for r in made if r["result"]["error"] is not None]
            finished = len(made) - len(errors)
            values = {"Errors": len(errors), "RateLimited": sum("429" in e for e in errors), "Finished": finished,
                      "RightOfFinished": f"{100 * s['right'] / finished:.0f}" if finished else "0",
                      "Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}"}
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    lines += comparison(config, grouped) + redundancy()
    return "\n".join(lines) + "\n"


def repeats(results: list[dict]) -> list[float]:
    """The mean input tokens of each repeat: a case's runs in the order they started, the k-th of every case together."""
    by_case: dict[str, list[dict]] = {}
    for r in sorted(results, key=lambda r: r["run"]["started_at"]):
        by_case.setdefault(r["run"]["case"], []).append(r)
    rounds = min(len(made) for made in by_case.values())
    return [mean(made[k]["efficiency"]["tokens"]["input"] for made in by_case.values()) for k in range(rounds)]


def change(ours: float, base: float) -> str:
    """The relative change from base to ours in percent, with its sign, to 1 decimal."""
    value = 100 * (ours - base) / base
    return f"{'+' if value > 0.05 else ''}{value:.1f}" if abs(value) >= 0.05 else "0.0"


def comparison(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> list[str]:
    """Section 8's macros, on the first model: per task and over all tasks, e.g. \\CmpPromptContextPackerInputChange."""
    model, lines = config.models[0], []
    scopes = [(task, [task]) for task in config.tasks] + [("all", config.tasks)]
    lower_total = 0
    for name, tasks in scopes:
        base = [r for t in tasks for r in grouped[t, config.baseline, model]]
        ours = [r for t in tasks for r in grouped[t, config.ours, model]]
        b, o = stats(base), stats(ours)
        values = {"Runs": b["runs"], "BaseRight": b["right"], "OursRight": o["right"],
                  "BaseInput": f"{b['input']:,.0f}", "OursInput": f"{o['input']:,.0f}", "InputChange": change(o["input"], b["input"]),
                  "BaseCalls": f"{b['calls']:.1f}", "OursCalls": f"{o['calls']:.1f}",
                  "BaseSeconds": f"{b['seconds']:.1f}", "OursSeconds": f"{o['seconds']:.1f}", "SecondsChange": change(o["seconds"], b["seconds"]),
                  "BaseCost": f"{b['cost']:.2f}", "OursCost": f"{o['cost']:.2f}", "CostChange": change(o["cost"], b["cost"]),
                  "BaseCachedShare": f"{100 * b['cached'] / b['input']:.0f}", "OursCachedShare": f"{100 * o['cached'] / o['input']:.0f}"}
        if name != "all":
            rb, ro = repeats(base), repeats(ours)
            lower = sum(x < y for x, y in zip(ro, rb))
            lower_total += lower == len(rb)
            values |= {"Repeats": len(rb), "LowerInRepeats": lower}
        lines += [f"\\newcommand{{\\{macro('cmp', name, key)}}}{{{value}}}" for key, value in values.items()]
    lines.append(f"\\newcommand{{\\CmpTasksLowerEveryRepeat}}{{{lower_total}}}")
    return lines


TOKEN = re.compile(r"\w+|[^\w\s]")


def redundancy() -> list[str]:
    """How much of a Codex run's tool output repeats earlier output of the same run, over every Codex run in outputs/ at
    the benchmark's current version: exact repeats, near repeats (Jaccard 0.6 or more on 5-token shingles) whose line
    diff is at most 70% of the text, as MinHash dedup would send them, and repeated lines of 20 characters or more."""
    version, runs_seen, results, saved, repeated_lines, total = plugins.benchmark_version(), 0, 0, 0, 0, 0
    for path in sorted((ROOT / "outputs").glob("*--harness-codex--*/result.json")):
        if json.loads(path.read_text(encoding="utf-8"))["run"]["benchmark_version"] != version:
            continue
        entries = json.loads((path.parent / "transcript.json").read_text(encoding="utf-8"))["entries"]
        texts = [e["content"] for e in entries if e["type"] == "tool_result" and isinstance(e["content"], str)]
        runs_seen, results = runs_seen + 1, results + len(texts)
        seen, lines_seen = [], set()
        for text in texts:
            total += len(text)
            for line in text.splitlines():
                if len(line.strip()) >= 20:
                    repeated_lines += (len(line) + 1) * (line.strip() in lines_seen)
                    lines_seen.add(line.strip())
            words = TOKEN.findall(text)
            shingles = {tuple(words[i:i + 5]) for i in range(max(0, len(words) - 4))}
            if len(text) >= 200:
                if any(text == old for old, _ in seen):
                    saved += len(text)
                elif seen:
                    old, best = max(seen, key=lambda p: len(shingles & p[1]) / max(1, len(shingles | p[1])))
                    if len(shingles & best) / max(1, len(shingles | best)) >= 0.6:
                        diff = "".join(difflib.unified_diff(old.splitlines(True), text.splitlines(True), n=0))
                        saved += max(0, len(text) - len(diff)) if len(diff) <= 0.7 * len(text) else 0
            seen.append((text, shingles))
    return [f"\\newcommand{{\\RedundancyRuns}}{{{runs_seen:,}}}", f"\\newcommand{{\\RedundancyResults}}{{{results:,}}}",
            f"\\newcommand{{\\RedundancyDedupShare}}{{{100 * saved / max(1, total):.1f}}}",
            f"\\newcommand{{\\RedundancyLineShare}}{{{100 * repeated_lines / max(1, total):.1f}}}"]


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then every failed run with the verifier's reason or the harness's error."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for model in config.models:
            for harness in config.harnesses:
                if (task, harness, model) not in grouped:
                    continue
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
    top.legend(fontsize=8, ncol=len(config.harnesses), loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False,
               title=model, title_fontsize=9)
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
