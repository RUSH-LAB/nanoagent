"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states, and the two sweep commands), task0.tex (one table per task) and main_plot.pdf, and,
through repeats.py, the repeat analysis of the base harness against the variant (repeats.tex and repeats_plot.pdf) and
of every reference harness on every model (census.tex), and, through batch.py, how the batch-read variants were used
(batch.tex). A run
counts when it is of its task's current code and the benchmark's current version, as in ./run.sh view, and, for a variant
(a harness with a folder in harnesses/), of its current code too: a sweep starts a changed variant's runs afresh but leaves
the earlier ones in outputs/, where ./run.sh view still shows them; repeats.tex counts them apart. Every case of every
task needs at least one such run on every harness and model listed, a variant only on the models report.yaml gives it,
or the script fails naming the first missing one. A run that ended in an error (a 429 from the provider, say) is a
failure, with its error as the reason.
"""

import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(HERE))

import batch  # noqa: E402
import cases  # noqa: E402
import plugins  # noqa: E402
import repeats  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
# Categorical colors in a fixed order, one per harness as listed (adjacent pairs pass the colorblind and
# normal-vision separation checks on white); the tables carry every value the figures show.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
NO_ANSWER = re.compile(r"\bno (?:<answer>|answer block)", re.IGNORECASE)


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    # The harness the variant builds on and the variant, compared call by call in repeats.tex (repeats.py).
    base: str = "pi"
    variant: str = "pi-toolcache"
    # The batch-read variants (harnesses/pi-toolcache-batch/ and pi-toolcache-v5/), each compared with the base on
    # each of batch_models (the first model when empty), and whose use batch.tex reports; none when empty.
    batch: list[str] = field(default_factory=list)
    batch_models: list[str] = field(default_factory=list)


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def variants_of(config: ReportConfig) -> dict[str, list[str]]:
    """Each variant and the models it ran on: the variant on the first model, and each batch variant on its models."""
    found = {config.variant: config.models[:1]}
    for variant in config.batch:
        found[variant] = list(config.batch_models) or config.models[:1]
    return found


def models_of(config: ReportConfig, harness: str) -> list[str]:
    """The models a harness runs on in the report: every one listed, but a variant only those it ran on."""
    return list(variants_of(config).get(harness, config.models))


def comparisons(config: ReportConfig) -> list[tuple[str, str]]:
    """Each (variant, model) the report compares with the base on that model."""
    return [(variant, model) for variant, models in variants_of(config).items() for model in models]


def runs(config: ReportConfig) -> tuple[dict[tuple[str, str, str], list[dict]], list[dict]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one; and the runs of earlier
    versions of a variant (a harness with a folder in harnesses/, whose runs' harness_version ends in +<its code hash>,
    run.harness_version), which are not counted with the current ones."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    variants = {harness: plugins.code_hash(ROOT / "harnesses" / harness) for harness in config.harnesses if (ROOT / "harnesses" / harness).is_dir()}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    older: list[dict] = []
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            result["_folder"] = str(path.parent)
            if run["harness"] in variants and not run["harness_version"].endswith("+" + variants[run["harness"]]):
                older.append(result)
            else:
                found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in config.harnesses:
            for model in models_of(config, harness):
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    if not (made := found.get((task, case.id, harness, model))):
                        raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                    grouped[task, harness, model] += made
    return grouped, older


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    error = result["result"]["error"]
    if error is None:
        return home(result["result"]["check"]["reason"])
    # The full 402 response contains account metadata; only the cause belongs in the report.
    if "with 402:" in error and "openrouter_credits" in error:
        return "OpenRouter HTTP 402: insufficient credit for the requested token limit (not graded)"
    return home(error)


def home(text: str) -> str:
    """The text with a home directory written as ~, so the report names no account."""
    return re.sub(r"/(?:Users|home)/[^/\s'\"]+", "~", text)


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, runs that ended in an error, mean tokens (input, of it cached and not, output), seconds (in all and
    in tools), model calls and tool calls per run, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "errors": sum(r["result"]["error"] is not None for r in results),
        "cached": mean(t["cached_input"] for t in tokens),
        "uncached": mean(t["input"] - t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "tool_seconds": mean(r["efficiency"]["seconds"]["tools"] for r in results),
        "model_calls": mean(r["efficiency"]["model_calls"] for r in results),
        "calls": mean(r["efficiency"]["tool_calls"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def change(before: float, after: float) -> str:
    """The change from before to after, in whole percent with its sign (0 without one)."""
    if not before:
        return "--"
    value = round(100 * (after - before) / before)
    return f"{value:+d}" if value else "0"


def values_of(s: dict[str, float]) -> dict[str, str]:
    """A stats dict's macros' values, as the report prints them."""
    return {
        "Runs": str(s["runs"]),
        "Right": str(s["right"]),
        "Errors": str(s["errors"]),
        "Wrong": str(s["runs"] - s["right"] - s["errors"]),
        "Accuracy": f"{100 * s['right'] / s['runs']:.0f}",
        "Input": f"{s['input']:,.0f}",
        "Cached": f"{s['cached']:,.0f}",
        "Uncached": f"{s['uncached']:,.0f}",
        "CachedShare": f"{100 * s['cached'] / s['input']:.0f}" if s["input"] else "--",
        "Output": f"{s['output']:,.0f}",
        "Seconds": f"{s['seconds']:.1f}",
        "Cost": f"{s['cost']:.2f}",
        "CostPerRun": f"{s['cost'] / s['runs']:.4f}",
        "CostPerRight": f"{s['cost'] / s['right']:.4f}" if s["right"] else "--",
        "InputPerRight": f"{s['input'] * s['runs'] / s['right']:,.0f}" if s["right"] else "--",
        "Calls": f"{s['calls']:.1f}",
        "ModelCalls": f"{s['model_calls']:.1f}",
        "InputPerCall": f"{s['input'] / s['model_calls']:,.0f}" if s["model_calls"] else "--",
        "ToolShare": f"{100 * s['tool_seconds'] / s['seconds']:.0f}" if s["seconds"] else "--",
    }


def fisher(right_a: int, runs_a: int, right_b: int, runs_b: int) -> float:
    """The two-sided p-value of Fisher's exact test that two harnesses' shares of runs right are the same: the chance,
    with the margins fixed, of a table as unlikely as the one seen or less."""
    total, rights = runs_a + runs_b, right_a + right_b

    def chance(k: int) -> float:
        return math.comb(runs_a, k) * math.comb(runs_b, rights - k) / math.comb(total, rights)

    seen = chance(right_a)
    return min(1.0, sum(p for k in range(max(0, rights - runs_b), min(runs_a, rights) + 1) if (p := chance(k)) <= seen * (1 + 1e-9)))


def compared(name: str, before: dict[str, float], after: dict[str, float]) -> list[str]:
    """\\Compare<name><Key>Change: the variant's change from the base, in percent, for each measure the report compares."""
    keys = {"Input": "input", "Cached": "cached", "Uncached": "uncached", "Output": "output", "Seconds": "seconds", "Calls": "calls", "ModelCalls": "model_calls"}
    found = {key: change(before[field], after[field]) for key, field in keys.items()}
    found["InputPerCall"] = change(before["input"] / before["model_calls"], after["input"] / after["model_calls"]) if before["model_calls"] and after["model_calls"] else "--"
    found["CostPerRun"] = change(before["cost"] / before["runs"], after["cost"] / after["runs"])
    p = fisher(int(before["right"]), int(before["runs"]), int(after["right"]), int(after["runs"]))
    found["RightP"] = "< 0.001" if p < 0.001 else f"{p:.3f}" if p < 0.01 else f"{p:.2f}"
    found["CostPerRight"] = change(before["cost"] / before["right"], after["cost"] / after["right"]) if before["right"] and after["right"] else "--"
    found["InputPerRight"] = change(before["input"] * before["runs"] / before["right"], after["input"] * after["runs"] / after["right"]) if before["right"] and after["right"] else "--"
    return [f"\\newcommand{{\\{macro('Compare', name)}{key}Change}}{{{value}}}" for key, value in found.items()]


def listed(names: list[str]) -> str:
    """A sweep's list argument, for \\texttt, breakable after each comma."""
    return ",\\allowbreak ".join(tex(name) for name in names)


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats (values_of), and per task its mean tool calls per run (e.g. ...OneSevenMeetingSlotFinderCalls, the course's
    difficulty measure on codex), and for the base and every variant on each model of a comparison all its stats per task
    (e.g. ...OneSevenMeetingSlotFinderInput); each variant's change from the base on each of its models, over all tasks
    and per task (\\ComparePiToolcacheBatchGeminiThreeOneFlashLiteInputChange, ...LiteMeetingSlotFinderInputChange:
    compared), and the same for the variant on the first model under shorter names (\\CompareInputChange,
    \\CompareMeetingSlotFinderInputChange); per model, over the reference harnesses, the runs, the failed runs, those
    that ended in an error and those whose final reply had no answer block (e.g. \\GeminiThreeOneFlashLiteFailures,
    ...Errors, ...NoAnswer); then \\TotalRuns and \\TotalCost of every run counted, and the sweeps that made the runs:
    \\SweepTaskZero (the reference harnesses on every model), \\SweepCompare (the base and the variant on the first model,
    with \\CompareRepeats, the fewest runs any case has on either) and, per variant, \\SweepComparePiToolcacheBatch (the
    base and that variant on its models, with \\CompareRepeatsPiToolcacheBatch); the spread across repeats (spread); and
    \\ModelNames, the models listed."""
    lines = []
    first = config.models[0]
    variants = variants_of(config)
    compared_models = {model for _, model in comparisons(config)}
    for harness in config.harnesses:
        for model in models_of(config, harness):
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values_of(s).items()]
            full = harness in variants or (harness == config.base and model in compared_models)
            for task in config.tasks:
                t = stats(grouped[task, harness, model])
                chosen = values_of(t) if full else {"Calls": values_of(t)["Calls"]}
                lines += [f"\\newcommand{{\\{macro(harness, short(model), task)}{key}}}{{{value}}}" for key, value in chosen.items()]

    def over(harness: str, model: str, tasks: list[str]) -> dict[str, float]:
        return stats([r for task in tasks for r in grouped[task, harness, model]])

    if (config.variant, first) in comparisons(config):
        lines += compared("", over(config.base, first, config.tasks), over(config.variant, first, config.tasks))
        for task in config.tasks:
            lines += compared(task, over(config.base, first, [task]), over(config.variant, first, [task]))
    for variant, model in comparisons(config):
        name = f"{variant} {short(model)}"
        lines += compared(name, over(config.base, model, config.tasks), over(variant, model, config.tasks))
        for task in config.tasks:
            lines += compared(f"{name} {task}", over(config.base, model, [task]), over(variant, model, [task]))
        lines.append(compare_table(config, grouped, variant, model))
    references = [harness for harness in config.harnesses if harness not in variants]
    for model in config.models:
        made = [r for task in config.tasks for harness in references for r in grouped[task, harness, model]]
        failed = [r for r in made if not right(r)]
        lines += [
            f"\\newcommand{{\\{macro(short(model))}Runs}}{{{len(made)}}}",
            f"\\newcommand{{\\{macro(short(model))}Failures}}{{{len(failed)}}}",
            f"\\newcommand{{\\{macro(short(model))}Errors}}{{{sum(r['result']['error'] is not None for r in made)}}}",
            f"\\newcommand{{\\{macro(short(model))}NoAnswer}}{{{sum(NO_ANSWER.search(why(r)) is not None for r in failed)}}}",
        ]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]

    def fewest(variant: str, models: list[str]) -> int:
        """The fewest runs any case has on the base or the variant, on any of the models."""
        per_case: dict[tuple[str, str, str, str], int] = {}
        for model in models:
            for task in config.tasks:
                for harness in (config.base, variant):
                    for r in grouped[task, harness, model]:
                        per_case[task, r["run"]["case"], harness, model] = per_case.get((task, r["run"]["case"], harness, model), 0) + 1
        return min(per_case.values())

    tasks = f"'tasks=[{listed(config.tasks)}]'"
    names = ["\\texttt{" + tex(model).replace("/", "/\\allowbreak ") + "}" for model in config.models]
    lines += [
        f"\\newcommand{{\\SweepTaskZero}}{{./run.sh sweep {tasks} 'harnesses=[{listed(references)}]' 'models=[{listed(config.models)}]' repeats=1}}",
        f"\\newcommand{{\\ModelNames}}{{{' and '.join([', '.join(names[:-1]), names[-1]] if len(names) > 1 else names)}}}",
    ]
    if (config.variant, first) in comparisons(config):
        repeats_made = fewest(config.variant, [first])
        lines += [
            f"\\newcommand{{\\SweepCompare}}{{./run.sh sweep {tasks} 'harnesses=[{listed([config.base, config.variant])}]' 'models=[{listed([first])}]' repeats={repeats_made}}}",
            f"\\newcommand{{\\CompareRepeats}}{{{repeats_made}}}",
        ]
        lines += spread(config, grouped, config.variant, first, repeats_made, ("Base", "Cache"), "SpreadTable")
    for variant, models in variants.items():
        made = fewest(variant, models)
        lines += [
            f"\\newcommand{{\\{macro('SweepCompare', variant)}}}{{./run.sh sweep {tasks} 'harnesses=[{listed([config.base, variant])}]' 'models=[{listed(models)}]' repeats={made}}}",
            f"\\newcommand{{\\{macro('CompareRepeats', variant)}}}{{{made}}}",
        ]
        for model in models:
            name = macro(variant, short(model))
            lines += spread(config, grouped, variant, model, fewest(variant, [model]), (f"{name}Base", f"{name}Variant"), f"SpreadTable{name}")
    return "\n".join(lines) + "\n"


def compare_table(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], variant: str, model: str) -> str:
    """\\CompareTable<Variant><Model>: per task and over all the tasks, the base's and the variant's runs right, mean input
    tokens and model calls per run, and the variant's change in each, in cost per run and in cost per run right."""
    rows = []
    for label, tasks in [*((tex(task), [task]) for task in config.tasks), ("All tasks", config.tasks)]:
        b = stats([r for task in tasks for r in grouped[task, config.base, model]])
        v = stats([r for task in tasks for r in grouped[task, variant, model]])
        rows.append(
            ("\\midrule " if label == "All tasks" else "")
            + f"{label} & {b['right']}/{b['runs']} & {v['right']}/{v['runs']} & {b['input']:,.0f} & {v['input']:,.0f} & {change(b['input'], v['input'])} & "
            f"{b['model_calls']:.1f} & {v['model_calls']:.1f} & {change(b['model_calls'], v['model_calls'])} & {change(b['cost'] / b['runs'], v['cost'] / v['runs'])} & "
            f"{change(b['cost'] / b['right'], v['cost'] / v['right']) if b['right'] and v['right'] else '--'} \\\\"
        )
    table = [
        "\\begin{center}\\scriptsize\\setlength{\\tabcolsep}{2pt}",
        "\\begin{tabular}{lrrrrrrrrrr}\\toprule",
        " & \\multicolumn{2}{c}{Runs right} & \\multicolumn{3}{c}{Input tokens per run} & \\multicolumn{3}{c}{Model calls per run} & \\multicolumn{2}{c}{Cost change (\\%)} \\\\",
        f"Task & \\texttt{{{tex(config.base)}}} & variant & \\texttt{{{tex(config.base)}}} & variant & change (\\%) & \\texttt{{{tex(config.base)}}} & variant & change (\\%) & per run & per right run \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]
    return f"\\newcommand{{\\{macro('CompareTable', variant, short(model))}}}{{" + "\n".join(table) + "}"


def spread(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]], variant: str, model: str, repeats_made: int, names: tuple[str, str], table_name: str) -> list[str]:
    """How stable a comparison is across its repeats: each case's runs on the base and the variant on the model taken in
    the order they started, the k-th run of every case making repeat k. Per task and harness, the runs right and the mean
    input tokens of each repeat (\\<table_name>); over all tasks, the lowest and highest of each across the repeats (e.g.
    \\SpreadBaseRightLow, \\SpreadCacheInputHigh, with names ("Base", "Cache"))."""

    def by_repeat(made: list[dict]) -> list[list[dict]]:
        cases: dict[tuple[str, str], list[dict]] = {}
        for r in made:
            cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r)
        ordered = [sorted(runs, key=lambda r: r["run"]["started_at"]) for runs in cases.values()]
        return [[runs[k] for runs in ordered] for k in range(repeats_made)]

    rows, lines = [], []
    for harness, name in zip((config.base, variant), names, strict=True):
        overall = by_repeat([r for task in config.tasks for r in grouped[task, harness, model]])
        rights = [sum(map(right, made)) for made in overall]
        inputs = [mean(r["efficiency"]["tokens"]["input"] for r in made) for made in overall]
        lines += [
            f"\\newcommand{{\\Spread{name}RightLow}}{{{min(rights)}}}",
            f"\\newcommand{{\\Spread{name}RightHigh}}{{{max(rights)}}}",
            f"\\newcommand{{\\Spread{name}Cases}}{{{len(overall[0])}}}",
            f"\\newcommand{{\\Spread{name}InputLow}}{{{min(inputs):,.0f}}}",
            f"\\newcommand{{\\Spread{name}InputHigh}}{{{max(inputs):,.0f}}}",
        ]
    for task in config.tasks:
        for harness in (config.base, variant):
            repeats = by_repeat(grouped[task, harness, model])
            right_by = " / ".join(f"{sum(map(right, made))}" for made in repeats)
            input_by = " / ".join(f"{mean(r['efficiency']['tokens']['input'] for r in made):,.0f}" for made in repeats)
            rows.append(f"{tex(task) if harness == config.base else ''} & \\texttt{{{tex(harness)}}} & {right_by} & {input_by} \\\\")
    table = [
        "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{4pt}",
        "\\begin{tabular}{llcc}\\toprule",
        f"Task & Harness & Runs right, repeats 1--{repeats_made} & Input tokens per run, repeats 1--{repeats_made} \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]
    return lines + [f"\\newcommand{{\\{table_name}}}{{" + "\n".join(table) + "}"]


def breakable(text: str) -> str:
    """LaTeX text (already escaped) that may break after a comma and inside a long hex string, such as a SHA-256 in a
    manifest diagnostic, so that no reason runs past the margin; every character stays."""
    text = re.sub(r"[0-9a-f]{16,}", lambda m: r"\allowbreak{}".join(re.findall(".{1,8}", m[0])), text)
    return text.replace(",", r",\allowbreak{}")


def short_why(result: dict) -> str:
    """Where and why a run failed, in a few words for the Task 0 tables: the kind of error, a missing answer block, or
    the start of the verifier's reason (the whole reason is in the appendix, task0_failures.tex)."""
    error = result["result"]["error"]
    if error is not None:
        error = home(error)
        if "ConnectionReset" in error:
            return "error: the provider reset the connection"
        if "402" in error and "credit" in error.lower():
            return "error: OpenRouter refused for lack of credit (HTTP 402)"
        if "timed out" in error.lower():
            return "error: a model request timed out"
        first = error.strip().splitlines()[0] if error.strip() else error
        return "error: " + (tex(first[:60]) + "\\ldots" if len(first) > 60 else tex(first))
    reason = why(result)
    if NO_ANSWER.search(reason):
        return "no answer block in the final reply"
    cut = reason[:70]
    return "wrong: " + breakable(tex(cut)) + ("\\ldots" if len(reason) > 70 else "")


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """Task 0's tables, one pair per task: a row per model and reference harness with the mean of each measurement over
    its runs (and of its tool calls) and the runs right; then where and why runs failed, a row per model, harness and
    short reason with the cases (short_why). Also the appendix: every failed run with the verifier's whole reason or
    the harness's whole error."""
    variants = variants_of(config)
    references = [harness for harness in config.harnesses if harness not in variants]
    parts, appendix = [], []
    for task in config.tasks:
        rows, failures, full = [], [], []
        for model in config.models:
            if rows:
                rows.append("\\midrule")
            first, failed_in_model, last_harness = True, False, None
            for harness in references:
                if (task, harness, model) not in grouped:
                    continue
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(
                    f"{tex(short(model)) if first else ''} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['calls']:.1f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\"
                )
                first = False
                cases: dict[str, list[str]] = {}
                for r in sorted(made, key=lambda r: r["run"]["case"]):
                    if not right(r):
                        cases.setdefault(short_why(r), []).append(r["run"]["case"])
                        full.append(f"\\item {tex(short(model))}, {tex(harness)}, case {r['run']['case']}: " + breakable(tex(why(r))))
                for reason, listed_cases in cases.items():
                    counted = {case: listed_cases.count(case) for case in dict.fromkeys(listed_cases)}
                    where = ", ".join(f"{case}" + (f" (\\texttimes{n})" if n > 1 else "") for case, n in counted.items())
                    if not failed_in_model and failures:
                        failures.append("\\midrule")
                    failures.append(f"{tex(short(model)) if not failed_in_model else ''} & {tex(harness) if harness != last_harness else ''} & {where} & {reason} \\\\")
                    failed_in_model, last_harness = True, harness
        parts += [
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{4pt}",
            "\\begin{tabular}{llrrrrrr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Tool calls & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
        ]
        if failures:
            parts += [
                "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{4pt}\\renewcommand{\\arraystretch}{1.1}",
                "\\begin{tabular}{@{}llp{0.17\\linewidth}>{\\raggedright\\arraybackslash}p{0.5\\linewidth}@{}}\\toprule",
                "Model & Harness & Failed cases & Where and why \\\\\\midrule",
                *failures,
                "\\bottomrule\\end{tabular}\\end{center}",
            ]
        else:
            parts.append("\\noindent No run of this task failed.\n")
        if full:
            appendix += [f"\\paragraph{{{tex(task)}.}}", "\\begin{itemize}\\setlength{\\itemsep}{0pt}\\small\\raggedright", *full, "\\end{itemize}"]
    return "\n".join(parts), "\n".join(appendix)


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The share of runs right and the mean input tokens per run, by task, a bar per harness, on the first model."""
    model = config.models[0]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
    width = 0.8 / len(config.harnesses)
    for i, harness in enumerate(config.harnesses):
        xs = [t + (i - (len(config.harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        color = PALETTE[i % len(PALETTE)]
        top.bar(xs, [100 * x["right"] / x["runs"] for x in s], width, label=harness, color=color, edgecolor="white", linewidth=0.8)
        bottom.bar(xs, [x["input"] for x in s], width, color=color, edgecolor="white", linewidth=0.8)
    for axis in (top, bottom):
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", color="#e6e6e6", linewidth=0.6)
        axis.set_axisbelow(True)
    top.set_ylim(0, 125)
    top.set_yticks(range(0, 101, 20))
    top.set_ylabel("Runs right (%)")
    bottom.set_ylabel("Input tokens per run")
    bottom.set_xticks(range(len(config.tasks)), config.tasks, rotation=20, ha="right", fontsize=8)
    top.legend(fontsize=8, ncol=len(config.harnesses), loc="upper center")
    top.set_title(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")


def main(config: ReportConfig) -> None:
    grouped, older = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    tables, failures = task0(config, grouped)
    (HERE / "task0.tex").write_text(tables, encoding="utf-8")
    (HERE / "task0_failures.tex").write_text(failures, encoding="utf-8")
    figure(config, grouped)
    repeats.write(config.tasks, config.models[0], config.base, config.variant, grouped, older)
    references = [harness for harness in config.harnesses if harness not in variants_of(config)]
    repeats.census(config.tasks, [(harness, model) for harness in references for model in config.models], grouped)
    if config.batch:
        batch.write(config.tasks, config.base, config.batch, list(config.batch_models) or config.models[:1], grouped)
    cases.write(config.tasks)
    print(f"wrote numbers.tex, task0.tex, task0_failures.tex, main_plot.pdf, repeats.tex, repeats_plot.pdf, census.tex, cases.tex{' and batch.tex' if config.batch else ''} in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
