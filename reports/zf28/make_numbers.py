"""The report's numbers, tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every Task 0 number the report states), task0.tex (the baseline harness's Task 0 table, for the report's body) and
task0_appendix.tex (one table per other reference harness), with a red placeholder row for each pending task (a task
whose runs are still to come). It then runs compare.py (the comparison with pi-repl and
main_plot.pdf) and prompts.py (prompts.tex). A run counts when it is of its task's current code and the benchmark's
current version, as in ./run.sh view. Every case of every task needs at least one such run on every harness and model
listed, or the script fails naming the first missing one. A run that ended in an error (a 429 from the provider, say) is
a failure, with its error as the reason.
"""

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean

from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(HERE))

import compare  # noqa: E402
import plugins  # noqa: E402
import prompts  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
# A model's short name in tables; the report's text gives the full names.
LABELS = {"deepseek/deepseek-v4.1-flash-1017": "DeepSeek", "z-ai/glm-5.3-flash": "GLM"}
# The longest failure reason a table prints; a longer one ends in "...".
REASON = 160


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    baseline: str = MISSING
    # Tasks whose runs are still to come: each table shows them as a red placeholder row (the report's \\aw).
    pending: list[str] = field(default_factory=list)


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    text = text.replace("\\", "\x00")
    text = re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")
    text = text.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}").replace("\x00", r"\textbackslash{}")
    return text


def short(model: str) -> str:
    return model.split("/")[-1]


def label(model: str) -> str:
    return LABELS.get(model, short(model))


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
    reason = result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]
    return reason if len(reason) <= REASON else reason[:REASON].rstrip() + "..."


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
    if "codex" in config.harnesses:
        # The course's difficulty measure: codex's average tool calls per case on the first model, e.g. \\FlightRouterCodexTools.
        for task in config.tasks:
            calls = mean(r["efficiency"]["tool_calls"] for r in grouped[task, "codex", config.models[0]])
            lines.append(f"\\newcommand{{\\{macro(task, 'codex tools')}}}{{{calls:.1f}}}")
    every = [r for made in grouped.values() for r in made]
    cases = sum(len(plugins.use_cases(task)) for task in config.tasks)
    lines += [f"\\newcommand{{\\TaskCount}}{{{len(config.tasks)}}}", f"\\newcommand{{\\CaseCount}}{{{cases}}}"]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    return "\n".join(lines) + "\n"


def table(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], harness: str) -> str:
    """One harness's table: a row per task and model with the mean of each measurement over its runs and the runs right.
    Below it, failures_<harness>.tex, a summary of the failed runs kept by hand, when it exists; else the generated list
    of every failed run with the verifier's reason or the harness's error, which is always written to
    failures_<harness>_generated.tex to check the summary against."""
    rows, failures = [], []
    for task in config.tasks:
        for i, model in enumerate(config.models):
            made = grouped[task, harness, model]
            s = stats(made)
            name = tex(task) if i == 0 else ""
            rows.append(f"{name} & {label(model)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
            failures += [f"{label(model)}, {tex(task)} {r['run']['case']}: {tex(why(r))}" for r in made if not right(r)]
        if task != config.tasks[-1] or config.pending:
            rows.append("\\addlinespace")
    for task in config.pending:
        for i, model in enumerate(config.models):
            name = f"\\aw{{{tex(task)}}}" if i == 0 else ""
            rows.append(f"{name} & \\aw{{{label(model)}}} & " + " & ".join(["\\aw{--}"] * 5) + " \\\\")
    (HERE / f"failures_{harness}_generated.tex").write_text(
        "{\\footnotesize\\noindent\\textbf{Failures.} " + ("; ".join(failures) if failures else "none") + ".}\n", encoding="utf-8")
    return "\n".join([
        "\\begin{center}\\footnotesize",
        "\\begin{tabular}{llrrrcr}\\toprule",
        "Task & Model & Cached & Input & Output & Right & Latency (s) \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
        f"\\InputIfFileExists{{failures_{harness}.tex}}{{}}{{\\input{{failures_{harness}_generated.tex}}}}\n",
    ])


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    (HERE / "task0.tex").write_text(table(config, grouped, config.baseline), encoding="utf-8")
    others = [h for h in config.harnesses if h != config.baseline]
    (HERE / "task0_appendix.tex").write_text("\n".join(
        f"\\subsection*{{\\texttt{{{tex(h)}}}}}\n{table(config, grouped, h)}" for h in others), encoding="utf-8")
    print(f"wrote numbers.tex, task0.tex and task0_appendix.tex in {HERE}")
    compare.main(config.tasks, config.pending)
    prompts.main()


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
