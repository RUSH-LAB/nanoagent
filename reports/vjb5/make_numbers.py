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
    # The comparison of sections 5, 7 and 8: the baseline harness, then the variant, each on every model.
    compare: list[str] = MISSING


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
        result["folder"] = path.parent
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    # A run the benchmark stopped before it wrote result.json leaves setup_error.txt: a failure, with its last line as
    # the error, and no measurements.
    models = {model.replace("/", "_"): model for model in config.models}
    for path in sorted((ROOT / "outputs").glob("*/setup_error.txt")):
        name = dict(re.findall(r"(task-code-hash|benchmark-version|harness-version|task|case|harness|model)-(.+?)(?=--|$)", path.parent.name))
        if name["benchmark-version"] == version and hashes.get(name["task"]) == name["task-code-hash"] and name["model"] in models:
            error = path.read_text(encoding="utf-8").strip().splitlines()[-1]
            run = {"task": name["task"], "case": name["case"], "harness": name["harness"], "model": models[name["model"]]}
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(
                {"run": run, "result": {"error": error, "check": None}, "efficiency": None})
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


KINDS = [  # every kind of failure, in the order the summary lists them
    "No <answer> block in the final reply",
    "Dollar signs or commas left out or garbled",
    "A value off by less than $1 (rounding)",
    "A wrong value",
    "Answer lines missing or extra",
    "The benchmark lost track of a tool call (proxy bookkeeping)",
    "Provider rate limit or provider error",
    "The harness reported incomplete token usage",
    "Another harness error",
]


def why(result: dict) -> str:
    return result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]


def breakable(text: str, limit: int = 300) -> str:
    """A failure's reason for the page: cut at limit characters, with a line break allowed every 20 characters of a
    word, so ids and API errors stay within the margins."""
    text = text if len(text) <= limit else text[:limit] + " ..."
    return tex(re.sub(r"(\S{20})", "\\1\0", text)).replace("\0", "\\allowbreak{}")


def failures(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """The appendix: every failed run, by task, with the verifier's reason or the harness's error."""
    parts = []
    for task in config.tasks:
        lines = [f"{tex(short(model))}, {tex(harness)}, case {r['run']['case']}: {breakable(why(r))}"
                 for model in config.models for harness in config.harnesses
                 for r in grouped[task, harness, model] if not right(r)]
        parts.append(f"\\paragraph{{{tex(task)}.}} " + ("; ".join(lines) if lines else "none") + ".\n")
    return "\n".join(parts)


def number(text: str) -> float | None:
    found = re.search(r"-?[\d,]*\.?\d+", text)
    return float(found.group().replace(",", "")) if found and re.search(r"\d", found.group()) else None


def kind(result: dict) -> str:
    """The kind of a failed run, read from its error or its verifier's reason."""
    error = result["result"]["error"]
    if error is not None:
        if "never reported" in error or "no clock for" in error:
            return KINDS[5]
        if "OpenRouter answered" in error:
            return KINDS[6]
        if "reported no usage" in error:
            return KINDS[7]
        return KINDS[8]
    reason = result["result"]["check"]["reason"]
    if "no <answer>" in reason:
        return KINDS[0]
    pair = re.search(r"line \d+ is '(.*)', expected '(.*)'", reason) or re.search(r"has '(.*)' where '(.*)' belongs", reason)
    if pair is None:
        return KINDS[4]
    got, want = pair.groups()
    if ("$" in want and "$" not in got) or got.replace("$", "").replace(",", "") == want.replace("$", "").replace(",", ""):
        return KINDS[1]
    a, b = number(got.split(":", 1)[-1]), number(want.split(":", 1)[-1])
    if a is not None and b is not None and a != b and abs(a - b) < 1:
        return KINDS[2]
    return KINDS[3]


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, mean tokens and seconds per run over the runs that measured them, and total cost."""
    measured = [r for r in results if r["efficiency"] is not None]
    tokens = [r["efficiency"]["tokens"] for r in measured]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in measured),
        "cost": sum(r["efficiency"]["cost_usd"] for r in measured),
        "tools": mean(r["efficiency"]["tool_calls"] for r in measured),
        "calls": mean(r["efficiency"]["model_calls"] for r in measured),
    }


def repeats(results: list[dict]) -> list[list[dict]]:
    """The runs split into repeats: the k-th run of each case, in the order they started, is in repeat k."""
    cases: dict[str, list[dict]] = {}
    for r in sorted(results, key=lambda r: r["run"].get("started_at", "")):
        cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r)
    return [[made[k] for made in cases.values() if k < len(made)] for k in range(max(map(len, cases.values())))]


def compare(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, list[str]]:
    """Per model, a table of the baseline and the variant by task (runs right, mean tool calls, model calls, input and
    output tokens, cost per run and latency), with each repeat's accuracy and mean tool calls over all tasks; and the
    macros of the totals, e.g. \\DshPyrunDeepseekVFourOneFlashOneZeroOneSevenTools."""
    parts, lines = [], []
    for model in config.models:
        rows = []
        for task in [*config.tasks, None]:
            for harness in config.compare:
                made = [r for t in config.tasks for r in grouped[t, harness, model]] if task is None else grouped[task, harness, model]
                s = stats(made)
                name = r"\textbf{all}" if task is None else tex(task)
                rows.append(f"{name} & {tex(harness)} & {s['right']}/{s['runs']} & {s['tools']:.2f} & {s['calls']:.2f} & {s['input']:,.0f} & {s['output']:,.0f} & {1000 * s['cost'] / s['runs']:.2f} & {s['seconds']:.1f} \\\\")
                if task is None:
                    per = [stats(k) for k in repeats(made)]
                    key = macro(harness, short(model))
                    lines += [f"\\newcommand{{\\{key}{name}}}{{{value}}}" for name, value in {
                        "Calls": f"{s['calls']:.2f}", "PerRunCost": f"{1000 * s['cost'] / s['runs']:.2f}",
                        "Repeats": len(per), "RepeatAccuracy": ", ".join(f"{100 * x['right'] / x['runs']:.0f}" for x in per),
                        "RepeatTools": ", ".join(f"{x['tools']:.2f}" for x in per),
                        "RepeatInput": ", ".join(f"{x['input']:,.0f}" for x in per)}.items()]
            rows.append("\\midrule" if task is not None else "")
        parts += [f"\\paragraph{{{tex(short(model))}.}}", "\\begin{center}\\small", "\\begin{tabular}{llrrrrrrr}\\toprule",
                  "Task & Harness & Right & Tool calls & Model calls & Input & Output & Cost/run (m\\$) & Latency (s) \\\\\\midrule",
                  *rows, "\\bottomrule\\end{tabular}\\end{center}"]
    return "\n".join(parts) + "\n", lines


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; then \\TotalRuns and \\TotalCost of every run counted."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            values = {"Tools": f"{s['tools']:.2f}", "Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}"}
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    for task in config.tasks:
        for harness in config.harnesses:
            for model in config.models:
                made = grouped[task, harness, model]
                s = stats(made)
                key = macro(harness, short(model), task)
                lines += [f"\\newcommand{{\\{key}Right}}{{{s['right']}}}", f"\\newcommand{{\\{key}Runs}}{{{s['runs']}}}",
                          f"\\newcommand{{\\{key}Tools}}{{{s['tools']:.1f}}}", f"\\newcommand{{\\{key}Input}}{{{s['input']:,.0f}}}"]
    for harness in config.harnesses:
        for model in config.models:
            made = [r for task in config.tasks for r in grouped[task, harness, model]]
            missing = sum(1 for r in made if r["result"]["error"] is None and "no <answer>" in r["result"]["check"]["reason"])
            errors = sum(1 for r in made if r["result"]["error"] is not None)
            calling = sum(1 for r in made if "folder" in r and any(
                entry["type"] == "assistant_tool_call" and "run_python" in json.dumps(entry["content"])
                for entry in json.loads((r["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]))
            key = macro(harness, short(model))
            lines += [f"\\newcommand{{\\{key}NoAnswer}}{{{missing}}}", f"\\newcommand{{\\{key}Errors}}{{{errors}}}",
                      f"\\newcommand{{\\{key}CallsRunPython}}{{{calling}}}"]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every if r['efficiency']):.2f}}}"]
    return "\n".join(lines) + "\n"


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right;
    then, per model, how many runs of each task failed in each kind of way, and on which harnesses."""
    parts = []
    for task in config.tasks:
        rows = []
        for model in config.models:
            for harness in config.harnesses:
                s = stats(grouped[task, harness, model])
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
        parts += [
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
        ]
    heads = " & ".join(f"\\rotatebox{{90}}{{{tex(task)}}}" for task in config.tasks)
    left = "@{}>{\\raggedright\\arraybackslash}p"
    parts += ["\\par\\medskip\\noindent\\begin{minipage}{\\linewidth}",
              "\\textbf{Why runs failed.} Each failed run counted by kind and task, with the harnesses it happened on.",
              "\\begin{center}\\small", f"\\begin{{tabular}}{{{left}{{5cm}}{'r' * len(config.tasks)}r>{{\\raggedright\\arraybackslash}}p{{4.6cm}}@{{}}}}\\toprule",
              f"Kind of failure & {heads} & All & Harnesses (runs) \\\\"]
    for model in config.models:
        parts.append(f"\\midrule\\multicolumn{{{len(config.tasks) + 3}}}{{l}}{{\\textit{{{tex(short(model))}}}}} \\\\")
        counts = {(k, task, harness): 0 for k in KINDS for task in config.tasks for harness in config.harnesses}
        for task in config.tasks:
            for harness in config.harnesses:
                for r in grouped[task, harness, model]:
                    if not right(r):
                        counts[kind(r), task, harness] += 1
        for k in KINDS:
            per_task = [sum(counts[k, task, h] for h in config.harnesses) for task in config.tasks]
            if sum(per_task):
                per_harness = [f"{tex(h)} {n}" for h in config.harnesses if (n := sum(counts[k, task, h] for task in config.tasks))]
                cells = " & ".join(str(n) if n else "--" for n in per_task)
                parts.append(f"{tex(k)} & {cells} & {sum(per_task)} & {', '.join(per_harness)} \\\\")
    parts += ["\\bottomrule\\end{tabular}\\end{center}", "\\end{minipage}"]
    return "\n".join(parts) + "\n"


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The comparison on the first model, by task, a bar per harness: the share of runs right, the mean tool calls and the
    mean input tokens per run."""
    model = config.models[0]
    fig, panels = plt.subplots(3, 1, figsize=(7, 6.5), sharex=True)
    width = 0.8 / len(config.compare)
    for i, harness in enumerate(config.compare):
        xs = [t + (i - (len(config.compare) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        panels[0].bar(xs, [100 * x["right"] / x["runs"] for x in s], width, label=harness)
        panels[1].bar(xs, [x["tools"] for x in s], width)
        panels[2].bar(xs, [x["input"] for x in s], width)
    for panel, label in zip(panels, ["Runs right (%)", "Tool calls per run", "Input tokens per run"]):
        panel.set_ylabel(label)
    panels[2].set_xticks(range(len(config.tasks)), config.tasks, rotation=20, ha="right", fontsize=8)
    panels[0].legend(fontsize=8, ncol=len(config.compare))
    panels[0].set_title(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    table, macros = compare(config, grouped)
    (HERE / "numbers.tex").write_text(numbers(config, grouped) + "\n".join(macros) + "\n", encoding="utf-8")
    (HERE / "compare.tex").write_text(table, encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    (HERE / "failures.tex").write_text(failures(config, grouped), encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, failures.tex, compare.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
