"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task), experiment.tex (the experiment's tables),
verifiers.tex (every verifier through the benchmark's verifier check) and main_plot.pdf. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every reference harness on every model, and on every experiment harness on the first model, or the script fails
naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import importlib.util
import json
import re
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import check  # noqa: E402
import plugins  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    experiment: list[str] = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def pairs(config: ReportConfig) -> list[tuple[str, str]]:
    """Every (harness, model) the report reads: each reference harness on every model (Task 0), and each experiment
    harness on the first model."""
    return [(h, m) for h in config.harnesses for m in config.models] + [(h, config.models[0]) for h in config.experiment]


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
        for harness, model in pairs(config):
            grouped[task, harness, model] = []
            for case in plugins.use_cases(task):
                if not (made := found.get((task, case.id, harness, model))):
                    raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                grouped[task, harness, model] += made
    return grouped


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    """The verifier's reason, or the harness's error cut before any response body it quotes (a provider's JSON or HTML
    page), with the provider's error code from that body when it gives one."""
    error = result["result"]["error"]
    if error is None:
        return result["result"]["check"]["reason"]
    code = re.search(r'"provider_error_code":"([^"]+)"', error)
    return re.split(r": [{<]", error, maxsplit=1)[0] + (f" ({code[1]})" if code else "")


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
        "cost_per_run": mean(r["efficiency"]["cost_usd"] for r in results),
        "model_calls": mean(r["efficiency"]["model_calls"] for r in results),
    }


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; then \\TotalRuns and \\TotalCost of every run counted."""
    lines = []
    for harness, model in pairs(config):
        s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
        values = {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Input": f"{s['input']:,.0f}",
                  "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.4f}",
                  "CostPerRun": f"{s['cost_per_run']:.4f}", "ModelCalls": f"{s['model_calls']:.1f}"}
        lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    lines += [f"\\newcommand{{\\{key}}}{{{value}}}" for key, value in design(config, grouped).items()]
    return "\n".join(lines) + "\n"


def design(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> dict[str, str]:
    """The experiment's design counts: tasks, cases and models, the tool catalog's size and split_amount's place in it
    (from the first experiment harness's tool_server.py), the Ns of the experiment harnesses, and the fewest runs any
    case has on any of them; and the lowest and highest of the tasks' mean tool calls on codex and the first model, the
    announcement's measure of a task's difficulty."""
    cases = {task: len(plugins.use_cases(task)) for task in config.tasks}
    if len(set(cases.values())) != 1:
        raise SystemExit(f"the tasks have different numbers of use cases: {cases}")
    spec = importlib.util.spec_from_file_location("tool_server", ROOT / "harnesses" / config.experiment[0] / "tool_server.py")
    server = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(server)
    names = [entry[0] for entry in server.CATALOG]
    ns = sorted({int(harness.rsplit("-", 1)[1]) for harness in config.experiment})
    repeats = min(Counter((task, r["run"]["case"]) for task in config.tasks for r in grouped[task, harness, config.models[0]]).most_common()[-1][1] for harness in config.experiment)
    codex = [mean(r["efficiency"]["tool_calls"] for r in grouped[task, "codex", config.models[0]]) for task in config.tasks]
    return {"MinCodexToolCalls": f"{min(codex):.1f}", "MaxCodexToolCalls": f"{max(codex):.1f}", "NumTasks": str(len(config.tasks)), "CasesPerTask": str(cases[config.tasks[0]]), "NumCases": str(sum(cases.values())),
            "NumModels": str(len(config.models)), "NumExperimentHarnesses": str(len(config.experiment)), "CatalogSize": str(len(names)),
            "SplitAmountPosition": str(names.index("split_amount") + 1), "ExperimentNs": ", ".join(map(str, ns[:-1])) + f" and {ns[-1]}",
            "MaxN": str(ns[-1]), "ExperimentRepeats": str(repeats)}


def repeat_means(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], harness: str, key) -> list[float]:
    """The mean of key(run) over each repeat of the experiment on the first model: repeat i holds every case's i-th
    run by start time, for the first \\ExperimentRepeats repeats."""
    by_case: dict[tuple[str, str], list[dict]] = {}
    for task in config.tasks:
        for r in grouped[task, harness, config.models[0]]:
            by_case.setdefault((task, r["run"]["case"]), []).append(r)
    ordered = [sorted(made, key=lambda r: r["run"]["started_at"]) for made in by_case.values()]
    return [mean(key(made[i]) for made in ordered) for i in range(min(len(made) for made in ordered))]


def experiment(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """experiment.tex: a table over all the tasks, a row per harness (pi, then the experiment's) with runs right, mean
    input and cached tokens, mean cost and model calls per run, and the lowest and highest mean cost per run of a single
    repeat; then a table per task. And the macros the results text states: how much the mean cost per run grows from
    the smallest N to the largest, eager and lazy, and how much less lazy costs than eager at the largest N, over all
    the tasks (\\EagerCostGrowth) and for each (\\BillSplitEagerCostGrowth)."""
    model, harnesses = config.models[0], ["pi", *config.experiment]
    header = "Harness & Right & Input (incl.\\ cached) & Cached & Cost/run (\\$) & Model calls & Cost/run by repeat (\\$) \\\\\\midrule"
    rows = []
    for harness in harnesses:
        s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
        spread = repeat_means(config, grouped, harness, lambda r: r["efficiency"]["cost_usd"])
        rows.append(f"{tex(harness)} & {s['right']}/{s['runs']} & {s['input']:,.0f} & {s['cached']:,.0f} & {s['cost_per_run']:.4f} & {s['model_calls']:.1f} & {min(spread):.4f}--{max(spread):.4f} \\\\")
    parts = ["\\begin{table}[H]\\centering\\footnotesize",
             f"\\caption{{The experiment over all {len(config.tasks)} tasks on \\texttt{{{tex(short(model))}}}: runs right, and the mean per run over each harness's runs.}}",
             "\\begin{tabular}{lrrrrrr}\\toprule", header, *rows, "\\bottomrule\\end{tabular}\\end{table}"]
    tables = []
    for task in config.tasks:
        lines = []
        for harness in harnesses:
            s = stats(grouped[task, harness, model])
            lines.append(f"{tex(harness)} & {s['right']}/{s['runs']} & {s['input']:,.0f} & {s['cost_per_run']:.4f} & {s['model_calls']:.1f} \\\\")
        tables.append("\n".join(["\\begin{minipage}[t]{0.49\\linewidth}\\centering\\footnotesize\\setlength{\\tabcolsep}{4pt}",
                                 f"\\caption{{\\texttt{{{tex(task)}}}.}}", "\\begin{tabular}{lrrrr}\\toprule",
                                 "Harness & Right & Input & Cost/run (\\$) & Calls \\\\\\midrule", *lines, "\\bottomrule\\end{tabular}\\end{minipage}"]))
    for i in range(0, len(tables), 2):
        parts += ["\\begin{table}[H]", "\\hfill\n".join(tables[i:i + 2]), "\\end{table}"]
    ns = sorted({int(h.rsplit("-", 1)[1]) for h in config.experiment})
    macros = []
    for name, tasks in [("", config.tasks), *[(macro(task), [task]) for task in config.tasks]]:
        per_run = {h: stats([r for task in tasks for r in grouped[task, h, model]])["cost_per_run"] for h in config.experiment}
        growth = {mode: 100 * (per_run[f"pi-{mode}-{ns[-1]}"] / per_run[f"pi-{mode}-{ns[0]}"] - 1) for mode in ("eager", "lazy")}
        saving = 100 * (1 - per_run[f"pi-lazy-{ns[-1]}"] / per_run[f"pi-eager-{ns[-1]}"])
        macros += [f"\\newcommand{{\\{name}EagerCostGrowth}}{{{signed(growth['eager'])}}}", f"\\newcommand{{\\{name}LazyCostGrowth}}{{{signed(growth['lazy'])}}}",
                   f"\\newcommand{{\\{name}LazySavingAtMaxN}}{{{saving:.0f}}}"]
    return "\n".join(parts) + "\n", "\n".join(macros) + "\n"


def signed(percent: float) -> str:
    """A whole percentage, a negative one with a minus sign rather than a hyphen."""
    return f"{percent:.0f}".replace("-", "\\textminus{}")


def verifiers(config: ReportConfig) -> tuple[str, str]:
    """verifiers.tex: for each task, how many of its use cases' verifiers pass the benchmark's own verifier check
    (check.check_verifier, run in the task's env/ as in a run): it computes EXPECTED, says right for a made-up run that
    gives EXPECTED, bare and with free text around it, and says wrong for the same run with one value changed, naming
    it. ./run.sh check runs this on use cases 001 to 005 only; this runs it on every case. Fails naming the first case
    whose verifier does not pass. And the macro \\VerifiersChecked, how many it checked."""
    rows, checked = [], 0
    for task in config.tasks:
        cases = plugins.use_cases(task)
        with tempfile.TemporaryDirectory() as scratch:
            environment = Path(scratch) / "venv"
            plugins.env_sync(plugins.task_folder(task) / "env", environment, offline=False)
            for case in cases:
                try:
                    check.check_verifier(case, check.DATES if case.relative else [None], plugins.task_folder(task) / case.verifier, environment)
                except ValueError as error:
                    raise SystemExit(f"{task} case {case.id}'s verifier fails the verifier check: {error}") from error
        checked += len(cases)
        rows.append(f"{tex(task)} & {len(cases)}/{len(cases)} \\\\")
    table = "\n".join(["\\begin{table}[H]\\centering\\small", "\\caption{Use cases whose verifier passes the benchmark's verifier check, by task.}",
                       "\\begin{tabular}{lc}\\toprule", "Task & Verifiers passing the check \\\\\\midrule", *rows, "\\bottomrule\\end{tabular}\\end{table}"]) + "\n"
    return table, f"\\newcommand{{\\VerifiersChecked}}{{{checked}}}\n"


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then every failed run with the verifier's reason or the harness's error, by model and harness, the runs that failed
    for the same reason listed together."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for model in config.models:
            if rows:
                rows.append("\\midrule")
            for i, harness in enumerate(config.harnesses):
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model)) if i == 0 else ''} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                by_reason: dict[str, Counter] = {}
                for r in made:
                    if not right(r):
                        by_reason.setdefault(why(r), Counter())[r["run"]["case"]] += 1
                if by_reason:
                    failures.append(f"\\item \\textbf{{{tex(short(model))}, {tex(harness)}}}: " + "; ".join(
                        ("case " if len(cases) == 1 else "cases ") + ", ".join(case + (f" ({n} runs)" if n > 1 else "") for case, n in sorted(cases.items()))
                        + f": {tex(reason)}" for reason, cases in by_reason.items()))
        parts += [
            "\\begin{table}[H]\\centering\\small",
            f"\\caption{{Task 0 on \\texttt{{{tex(task)}}}: the mean per run over each model and harness, and the runs right.}}",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{table}",
            "{\\footnotesize\\noindent\\textbf{Failures on \\texttt{" + tex(task) + "}.}" + (" None.}\n" if not failures else
             "\n\\begin{itemize}\\setlength{\\itemsep}{1pt}\\setlength{\\parskip}{0pt}\n" + "\n".join(failures) + "\n\\end{itemize}}\n"),
        ]
    return "\n".join(parts)


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The share of runs right and the mean input tokens per run, by task, on the first model (the report's caption names
    it): a bar for pi, its baseline, in grey, then the eager harnesses in oranges and the lazy ones in blues, each darker
    as N grows."""
    model = config.models[0]
    ns = sorted({int(h.rsplit("-", 1)[1]) for h in config.experiment})
    shades = [0.35 + 0.55 * i / max(len(ns) - 1, 1) for i in range(len(ns))]
    bars = [("pi", "0.55")]
    bars += [(f"pi-eager-{n}", plt.cm.Oranges(shade)) for n, shade in zip(ns, shades)]
    bars += [(f"pi-lazy-{n}", plt.cm.Blues(shade)) for n, shade in zip(ns, shades)]
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman"]})
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7.5, 5.5), sharex=True)
    width = 0.85 / len(bars)
    for i, (harness, colour) in enumerate(bars):
        xs = [t + (i - (len(bars) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        top.bar(xs, [100 * x["right"] / x["runs"] for x in s], width, label=harness, color=colour)
        bottom.bar(xs, [x["input"] for x in s], width, color=colour)
    top.set_ylabel("Runs right (%)")
    bottom.set_ylabel("Input tokens per run")
    bottom.set_xticks(range(len(config.tasks)), config.tasks, rotation=20, ha="right", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.legend(*top.get_legend_handles_labels(), loc="upper center", ncol=5, fontsize=7, frameon=False)
    fig.savefig(HERE / "main_plot.pdf")


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    tables, macros = experiment(config, grouped)
    checked, checked_macros = verifiers(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped) + macros + checked_macros, encoding="utf-8")
    (HERE / "verifiers.tex").write_text(checked, encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    (HERE / "experiment.tex").write_text(tables, encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, experiment.tex, verifiers.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
