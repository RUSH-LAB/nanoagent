"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task), comparison.tex (the variant against its baseline, per task
and model), repeats.tex (how often each reference harness repeats a tool call) and main_plot.pdf. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import ast
import difflib
import json
import math
import random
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
    # The comparison: the variant (our harness) against its baseline, both among the harnesses above.
    baseline: str = MISSING
    variant: str = MISSING
    # The variant's Bloom filter, as already_tried_server.py sets it, for its false positive rate at bloom_keys keys.
    bloom_bits: int = MISSING
    bloom_hashes: int = MISSING
    bloom_keys: int = MISSING
    # The text the variant's tool answers with in place of running a repeated command.
    bloom_note: str = MISSING
    # Bootstrap resamples (over cases) for the confidence intervals, and their seed.
    resamples: int = 10000
    seed: int = 0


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
            made = [r for task in config.tasks for r in grouped[task, harness, model]]
            kinds = {"Errors": sum(r["result"]["error"] is not None for r in made),
                     "NoAnswer": sum(r["result"]["error"] is None and not right(r) and "no <answer>" in why(r) for r in made)}
            kinds["Wrong"] = s["runs"] - s["right"] - kinds["Errors"] - kinds["NoAnswer"]
            lines += [f"\\newcommand{{\\{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in kinds.items()]
    for task in config.tasks:
        for harness in config.harnesses:
            for model in config.models:
                tools = mean(r["efficiency"]["tool_calls"] for r in grouped[task, harness, model])
                lines.append(f"\\newcommand{{\\{macro(task, harness, short(model))}Tools}}{{{tools:.1f}}}")
    lines.append(f"\\newcommand{{\\Resamples}}{{{config.resamples:,}}}")
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\TotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\TotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    return "\n".join(lines) + "\n"


def literals(text: str) -> list[tuple[int, int, object]]:
    """The quoted strings and [lists] a verifier wrote into its reason with repr, as (start, end, value), outermost only."""
    found, i = [], 0
    while i < len(text):
        if text[i] in "'\"[":
            for j in range(len(text), i, -1):  # the longest literal starting here
                if text[j - 1] != ("]" if text[i] == "[" else text[i]):
                    continue
                try:
                    value = ast.literal_eval(text[i:j])
                except (ValueError, SyntaxError, MemoryError, RecursionError):
                    continue
                if isinstance(value, (str, list)):
                    found.append((i, j, value))
                    i = j - 1
                    break
        i += 1
    return found


def listed(items: list) -> str:
    return ", ".join(repr(x) if "," in x else x for x in map(str, items)) or "nothing"


def route(stops: str) -> str:
    """A long route by its ends: 'Route: A > (18 stations) > B'."""
    label, _, path = stops.rpartition("Route: ")
    hops = [s.strip() for s in path.split(">")]
    return f"{label}Route: {hops[0]} > ({len(hops) - 2} stations) > {hops[-1]}" if len(hops) > 4 else stops


def difference(got: object, want: object) -> str:
    """Where an answer and the expected one differ: the items one has and the other lacks, the fields that differ in a
    comma-separated line, or else both values, a long route shown by its ends."""
    label = ""
    if isinstance(got, str) and isinstance(want, str):
        if ": " in got and got.split(": ", 1)[0] == want.split(": ", 1)[0]:
            label = got.split(": ", 1)[0] + ": "
            got, want = got.split(": ", 1)[1], want.split(": ", 1)[1]
        if label and (", " in got or ", " in want):
            got, want = ([x for x in v.split(", ") if x != "none"] for v in (got, want))
        elif "," in got or "," in want:
            g, w = got.split(","), want.split(",")
            if len(g) != len(w):
                return f"{label}{got!r} has {len(g)} fields, expected {len(w)}: {want!r}"
            return label + "; ".join(f"field {n} is {a!r}, expected {b!r}" for n, (a, b) in enumerate(zip(g, w), 1) if a != b)
    if isinstance(got, list) and isinstance(want, list):
        extra, missing = [x for x in got if x not in want], [x for x in want if x not in got]
        if not extra and not missing:
            return f"{label}the right items in another order: {listed(got)}"
        return f"{label}adds {listed(extra)} and misses {listed(missing)}"
    return f"{route(str(got))!r}, expected {route(str(want))!r}"


def brief(result: dict) -> str:
    """A failed run's reason, short enough for a table note but still saying what was wrong: a provider error up to its
    JSON body; a verifier's reason that gives the answer and the expected value with the two replaced by where they
    differ; a line that is not among the right ones with the closest right one; any other long route by its ends."""
    text = why(result)
    if result["result"]["error"] is not None:
        return text.split(": {", 1)[0]
    if len(text) <= 150:
        return text
    spans = literals(text)
    if len(spans) >= 2:
        (a0, a1, got), (b0, b1, want) = spans[:2]
        between = text[a1:b0].strip(" ,")
        if between in ("expected", "not"):
            lead = re.sub(r"\s*(got|is|are)\s*$", "", text[:a0]).strip()
            rest = text[b1:] if not text[b1:].startswith(": missing") else ""
            return (lead + (" " if lead == "the answer" else ": ") if lead else "") + difference(got, want) + rest
        if between.endswith("not one of") and isinstance(want, list):
            closest = difflib.get_close_matches(got, want, n=1, cutoff=0) or want[:1]
            return f"{text[:b0].rstrip()} the {len(want)} right lines; the closest is {closest[0]!r}" + text[b1:]
    for a0, a1, value in reversed(spans):
        if isinstance(value, str) and " > " in value:
            text = text[:a0] + repr(route(value)) + text[a1:]
        elif isinstance(value, list):
            text = text[:a0] + repr([route(v) if isinstance(v, str) else v for v in value]) + text[a1:]
    return text


def breakable(text: str) -> str:
    """Lets LaTeX break a long URL after a slash, ?, & or =, so no failure note runs into the margin."""
    return re.sub(r"(/|\?|\\&|=)", r"\1\\allowbreak{}", text)


def counted(cases: list[str]) -> str:
    """Case ids in order, each once, with how many of its runs failed this way when more than one."""
    return ", ".join(case + (f" ($\\times${cases.count(case)})" if cases.count(case) > 1 else "") for case in sorted(set(cases)))


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then every failed run, grouped by model, harness and reason, with the verifier's reason or the harness's error."""
    parts = []
    for task in config.tasks:
        rows, failures = [], {}
        for model in config.models:
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                for r in made:
                    if not right(r):
                        failures.setdefault((short(model), harness, brief(r)), []).append(r["run"]["case"])
        notes = [f"\\item {tex(model)}, {tex(harness)}, case{'s' if len(cases) > 1 else ''} {counted(cases)}: {breakable(tex(reason))}"
                 for (model, harness, reason), cases in failures.items()]
        parts += [
            "\\needspace{12\\baselineskip}",  # a task's name stays on the page of its table
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\noindent Failures" + (":" if notes else ": none.") ,
            *(["{\\footnotesize\\sloppy\\begin{itemize}\\setlength\\itemsep{0pt}", *notes, "\\end{itemize}}"] if notes else []),
            "",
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


def calls(result: dict) -> list[tuple[str, str, str]]:
    """The run's tool calls in order, each (tool, arguments as JSON, result text), from its transcript."""
    entries = json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    made, answers = [], {}
    for entry in entries:
        if entry["type"] == "assistant_tool_call":
            arguments = entry["content"].get("arguments")
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except ValueError:
                    arguments = " ".join(arguments.split())
            made.append((entry.get("tool_call_id"), entry["content"]["name"], json.dumps(arguments, sort_keys=True)))
        elif entry["type"] == "tool_result":
            answers[entry.get("tool_call_id")] = str(entry["content"])
    return [(name, arguments, answers.get(call, "")) for call, name, arguments in made]


def repeats(result: dict) -> int:
    """Tool calls that repeat an earlier call of the run exactly: the same tool, arguments and result."""
    seen, count = set(), 0
    for call in calls(result):
        count += call in seen
        seen.add(call)
    return count


def interval(differences: list[float], config: ReportConfig) -> tuple[float, float]:
    """A 95% percentile bootstrap interval for the mean of ``differences``, resampling cases."""
    rng = random.Random(config.seed)
    means = sorted(mean(rng.choice(differences) for _ in differences) for _ in range(config.resamples))
    return means[int(0.025 * config.resamples)], means[int(0.975 * config.resamples) - 1]


def paired(config: ReportConfig, grouped: dict, tasks: list[str], model: str, measure, keep=lambda result: True) -> list[float]:
    """Per case of ``tasks``, the variant's mean of ``measure`` over its kept runs minus the baseline's."""
    differences = []
    for task in tasks:
        for case in plugins.use_cases(task):
            sides = [[measure(r) for r in grouped[task, harness, model] if r["run"]["case"] == case.id and keep(r)]
                     for harness in (config.variant, config.baseline)]
            if all(sides):
                differences.append(mean(sides[0]) - mean(sides[1]))
    return differences


def comparison(config: ReportConfig, grouped: dict) -> tuple[str, str]:
    """The variant against the baseline, per model, for every task and all together: macros and a table."""
    lines, rows = [], []
    tokens = lambda r: r["efficiency"]["tokens"]["input"]  # noqa: E731
    for model in config.models:
        for task in [*config.tasks, "all"]:
            tasks = config.tasks if task == "all" else [task]
            name = lambda *key: macro("Cmp", task, short(model), *key)  # noqa: E731
            cells = []
            for side, harness in (("Base", config.baseline), ("Var", config.variant)):
                made = [r for t in tasks for r in grouped[t, harness, model]]
                s = stats(made)
                errors = sum(r["result"]["error"] is not None for r in made)
                tools = mean(r["efficiency"]["tool_calls"] for r in made)
                lines += [f"\\newcommand{{\\{name(side, key)}}}{{{value}}}" for key, value in
                          {"Runs": s["runs"], "Right": s["right"], "Errors": errors, "Input": f"{s['input']:,.0f}",
                           "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost'] / s['runs']:.4f}", "Tools": f"{tools:.1f}"}.items()]
                cells.append(f"{s['right']}/{s['runs']} & {s['input']:,.0f} & {s['seconds']:.1f}")
            differences = paired(config, grouped, tasks, model, tokens)
            low, high = interval(differences, config)
            base = stats([r for t in tasks for r in grouped[t, config.baseline, model]])["input"]
            lines += [f"\\newcommand{{\\{name('Diff')}}}{{{mean(differences):+,.0f}}}",
                      f"\\newcommand{{\\{name('DiffPct')}}}{{{100 * mean(differences) / base:+.1f}}}",
                      f"\\newcommand{{\\{name('Low')}}}{{{low:+,.0f}}}", f"\\newcommand{{\\{name('High')}}}{{{high:+,.0f}}}",
                      f"\\newcommand{{\\{name('Cases')}}}{{{len(differences)}}}"]
            clean = paired(config, grouped, tasks, model, tokens, keep=lambda r: r["result"]["error"] is None)
            low, high = interval(clean, config)
            lines += [f"\\newcommand{{\\{name('CleanDiff')}}}{{{mean(clean):+,.0f}}}",
                      f"\\newcommand{{\\{name('CleanLow')}}}{{{low:+,.0f}}}", f"\\newcommand{{\\{name('CleanHigh')}}}{{{high:+,.0f}}}"]
            shares = paired(config, grouped, tasks, model, lambda r: float(right(r)))
            better, worse = sum(d > 0 for d in shares), sum(d < 0 for d in shares)
            sign = min(1.0, 2 * sum(math.comb(better + worse, k) for k in range(min(better, worse) + 1)) / 2 ** (better + worse)) if better + worse else 1.0
            lines += [f"\\newcommand{{\\{name('Better')}}}{{{better}}}", f"\\newcommand{{\\{name('Worse')}}}{{{worse}}}",
                      f"\\newcommand{{\\{name('SignP')}}}{{{sign:.2f}}}"]
            variant = [r for t in tasks for r in grouped[t, config.variant, model] if r["result"]["error"] is None]
            used = [call for r in variant for call in calls(r)]
            lines += [f"\\newcommand{{\\{name('Notes')}}}{{{sum(config.bloom_note in call[2] for call in used)}}}",
                      f"\\newcommand{{\\{name('ToolRuns')}}}{{{sum(call[0].endswith('__run') for call in used)}}}",
                      f"\\newcommand{{\\{name('BashRuns')}}}{{{sum(call[0] == 'bash' for call in used)}}}",
                      f"\\newcommand{{\\{name('RepeatedRuns')}}}{{{sum(repeats(r) for r in variant)}}}"]
            label = "All tasks" if task == "all" else tex(task)
            rows.append(f"{tex(short(model))} & {label} & {cells[0]} & {cells[1]} & {mean(differences):+,.0f} [{low_high(differences, config)}] \\\\")
    table = ["\\begin{center}\\footnotesize", "\\begin{tabular}{llrrrrrrl}\\toprule",
             f" & & \\multicolumn{{3}}{{c}}{{{tex(config.baseline)}}} & \\multicolumn{{3}}{{c}}{{{tex(config.variant)}}} & \\\\",
             "Model & Task & Right & Input & Sec. & Right & Input & Sec. & Input diff.\\ [95\\% CI] \\\\\\midrule",
             *rows, "\\bottomrule\\end{tabular}\\end{center}"]
    return "\n".join(lines) + "\n", "\n".join(table) + "\n"


def low_high(differences: list[float], config: ReportConfig) -> str:
    low, high = interval(differences, config)
    return f"{low:+,.0f}, {high:+,.0f}"


def repetition(config: ReportConfig, grouped: dict) -> tuple[str, str]:
    """For each reference harness (every harness but the variant) and model: tool calls, exact repeats, runs with one."""
    lines, rows = [], []
    for model in config.models:
        for harness in [h for h in config.harnesses if h != config.variant]:
            made = [r for task in config.tasks for r in grouped[task, harness, model] if r["result"]["error"] is None]
            total = sum(len(calls(r)) for r in made)
            found = [repeats(r) for r in made]
            share = 100 * sum(found) / total if total else 0.0
            name = lambda key: macro("Rep", harness, short(model), key)  # noqa: E731
            lines += [f"\\newcommand{{\\{name('Calls')}}}{{{total:,}}}", f"\\newcommand{{\\{name('Repeats')}}}{{{sum(found)}}}",
                      f"\\newcommand{{\\{name('Share')}}}{{{share:.1f}}}", f"\\newcommand{{\\{name('Runs')}}}{{{sum(x > 0 for x in found)}}}",
                      f"\\newcommand{{\\{name('Of')}}}{{{len(made)}}}"]
            rows.append(f"{tex(short(model))} & {tex(harness)} & {len(made)} & {total:,} & {sum(found)} ({share:.1f}\\%) & {sum(x > 0 for x in found)} \\\\")
    bits, hashes, keys = config.bloom_bits, config.bloom_hashes, config.bloom_keys
    rate = (1 - math.exp(-hashes * keys / bits)) ** hashes
    mantissa, exponent = f"{rate:.1e}".split("e")
    lines += [f"\\newcommand{{\\BloomBits}}{{{bits:,}}}", f"\\newcommand{{\\BloomHashes}}{{{hashes}}}", f"\\newcommand{{\\BloomKeys}}{{{keys}}}",
              f"\\newcommand{{\\BloomFalsePositive}}{{{mantissa} \\times 10^{{{int(exponent)}}}}}"]
    table = ["\\begin{center}\\small", "\\begin{tabular}{llrrrr}\\toprule",
             "Model & Harness & Runs & Tool calls & Exact repeats & Runs with one \\\\\\midrule", *rows, "\\bottomrule\\end{tabular}\\end{center}"]
    return "\n".join(lines) + "\n", "\n".join(table) + "\n"


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    compared, compared_table = comparison(config, grouped)
    repeated, repeated_table = repetition(config, grouped)
    (HERE / "numbers.tex").write_text(numbers(config, grouped) + compared + repeated, encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    (HERE / "comparison.tex").write_text(compared_table, encoding="utf-8")
    (HERE / "repeats.tex").write_text(repeated_table, encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, comparison.tex, repeats.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
