"""The report's numbers, tables and figures, from the current runs in outputs/.

    uv run --with matplotlib reports/hx50/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it: numbers.tex (a macro for
every number the report states), task0.tex (one table per task: the reference harnesses on every model), results.tex
(the baseline and our variants on every model, by task), and the figures main_plot.pdf and right_plot.pdf. A run counts
when it is of its task's current code, the benchmark's current version and its harness's current version, as in
./run.sh view. Every case of every task needs at least one such run on every harness and model listed, or be named in
report.yaml's unrecorded, or the script fails naming the first missing one. A run that ended in an error (a 429 from the provider, say) is a failure, with its
error as the reason.
"""

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean, median, pstdev, quantiles

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import run as benchmark  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
# A shell command that only looks: every step of it changes folder, lists one or prints a file, and none writes or runs code.
LOOK = re.compile(r"\s*(cd|ls|find|cat|head|tail|wc|file|pwd|tree|stat|echo|sort|nl|sed\s+-n)\b[^><]*$", re.S)


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    # The reference harnesses of Task 0.
    harnesses: list[str] = MISSING
    # The reference harness our variants build on, and the variants.
    baseline: str = MISSING
    variants: list[str] = MISSING
    # A short name for each model, in the models' order, used in macro names only.
    nicknames: list[str] = MISSING
    # Runs the benchmark could not record (its runner failed, so they left no result.json), each as
    # "task case harness model :: the error the sweep printed": a failure with no measurements.
    unrecorded: list[str] = field(default_factory=list)


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def brief(task: str) -> str:
    """A task's name without its owner's prefix."""
    return task.removeprefix("sportsbrief-").removeprefix("sz-")


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, each with its folder, failing unless every case of the task has one."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    harnesses = list(dict.fromkeys([*config.harnesses, config.baseline, *config.variants]))
    releases = {harness: benchmark.harness_version(harness) for harness in harnesses}
    unrecorded = dict(entry.split(" :: ", 1) for entry in config.unrecorded)
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        made = result["run"]
        if made["benchmark_version"] == version and hashes.get(made["task"]) == made["task_code_hash"] and releases.get(made["harness"]) == made["harness_version"]:
            found.setdefault((made["task"], made["case"], made["harness"], made["model"]), []).append({**result, "folder": path.parent})
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in harnesses:
            for model in config.models:
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    if (error := unrecorded.get(f"{task} {case.id} {harness} {model}")) and not found.get((task, case.id, harness, model)):
                        grouped[task, harness, model].append({"run": {"task": task, "case": case.id, "harness": harness, "model": model}, "result": {"error": error}, "efficiency": None})
                        continue
                    if not (made := found.get((task, case.id, harness, model))):
                        raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                    grouped[task, harness, model] += made
    return grouped


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    return result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, and over the runs the benchmark recorded: mean requests, tool calls, tokens and seconds per
    run, and total cost."""
    runs, right_ = len(results), sum(map(right, results))
    results = [r for r in results if r["efficiency"] is not None]
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": runs,
        "right": right_,
        "requests": mean(r["efficiency"]["model_calls"] for r in results),
        "tools": mean(r["efficiency"]["tool_calls"] for r in results),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def measured(result: dict, measure: str) -> float:
    efficiency = result["efficiency"]
    return {"requests": efficiency["model_calls"], "input": efficiency["tokens"]["input"], "output": efficiency["tokens"]["output"], "seconds": efficiency["seconds"]["total"]}[measure]


def by_case(results: list[dict], measure: str) -> dict[tuple[str, str], float]:
    """Each case's mean of a measurement over its runs, a case being a task's."""
    cases: dict[tuple[str, str], list[float]] = {}
    for r in results:
        cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(measured(r, measure))
    return {case: mean(values) for case, values in cases.items()}


def spread(results: list[dict], measure: str) -> float:
    """The median, over the cases with two or more runs, of a measurement's coefficient of variation across a case's runs, in percent."""
    cases: dict[tuple[str, str], list[float]] = {}
    for r in results:
        cases.setdefault((r["run"]["task"], r["run"]["case"]), []).append(measured(r, measure))
    return median(100 * pstdev(values) / mean(values) for values in cases.values() if len(values) > 1)


def calls(result: dict) -> list[list[dict]]:
    """A run's tool calls, grouped by the model request that made them (the calls of one request share its time)."""
    entries = json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    groups: list[list[dict]] = []
    last = None
    for entry in entries:
        if entry["type"] != "assistant_tool_call":
            continue
        call = entry["content"] if isinstance(entry["content"], dict) else json.loads(entry["content"])
        if entry["t"] != last:
            groups.append([])
            last = entry["t"]
        groups[-1].append(call)
    return groups


def looks(call: dict) -> bool:
    """Whether a tool call only reads: the read tool, or a shell command whose every step lists a folder or prints a file."""
    arguments = call.get("arguments") if isinstance(call.get("arguments"), dict) else {}
    command = str(arguments.get("command", ""))
    return call.get("name") == "read" or call.get("name") == "bash" and all(LOOK.match(step) for step in re.split(r"&&|\|\||;|\||\n", command) if step.strip())


def opening(result: dict) -> int:
    """How many of a run's model requests, from its first, did nothing but read (the skill, the folder, a file)."""
    count = 0
    for group in calls(result):
        if not all(looks(call) for call in group):
            break
        count += 1
    return count


def code_runs(result: dict) -> int:
    """How many of a run's tool calls ran something: the shell calls that do more than look."""
    return sum(call.get("name") == "bash" and not looks(call) for group in calls(result) for call in group)


def loads_skill(result: dict) -> bool:
    """Whether the run read its skill's SKILL.md with a tool of the harness's own."""
    return any("SKILL.md" in json.dumps(call.get("arguments", "")) for group in calls(result) for call in group if not str(call.get("name", "")).startswith("mcp__"))


def opens(result: dict) -> int:
    """How many times the run called our tool."""
    return sum(call.get("name") == "mcp__case__open" for group in calls(result) for call in group)


def change(ours: float, base: float) -> str:
    """Ours against the baseline, in percent, signed."""
    return f"{100 * (ours - base) / base:+.1f}".replace("+", r"\texttt{+}").replace("-", "--")


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Macros: for each harness and model over all the tasks, its stats (as the template gives them); for the baseline
    and each variant, by task and over all tasks, its stats and its change from the baseline; how stable the measurements
    are over a case's runs; what the runs' first requests did; the tasks' sizes; and the totals."""
    lines = []

    def put(name: str, value) -> None:
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}")

    def over(harness: str, model: str, task: str | None) -> list[dict]:
        return [r for t in config.tasks if task in (t, None) for r in grouped[t, harness, model]]

    every = [r for made in grouped.values() for r in made if r["efficiency"] is not None]
    nick = dict(zip(config.models, config.nicknames))
    compared = [config.baseline, *config.variants]
    for harness in dict.fromkeys([*config.harnesses, *compared]):
        for model in config.models:
            s = stats(over(harness, model, None))
            for key, value in {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Requests": f"{s['requests']:.1f}", "Input": f"{s['input']:,.0f}",
                               "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}", "Cents": f"{100 * s['cost'] / s['runs']:.2f}"}.items():
                put(macro(harness, nick[model]) + key, value)
    for model in config.models:
        for harness in compared:
            for task in [*config.tasks, None]:
                made, base = over(harness, model, task), over(config.baseline, model, task)
                s, b = stats(made), stats(base)
                name = macro(harness, nick[model], brief(task) if task else "all")
                put(name + "Runs", s["runs"])
                put(name + "Right", s["right"])
                put(name + "Requests", f"{s['requests']:.1f}")
                put(name + "Tools", f"{s['tools']:.1f}")
                put(name + "Input", f"{s['input']:,.0f}")
                put(name + "Cached", f"{s['cached']:,.0f}")
                put(name + "Output", f"{s['output']:,.0f}")
                put(name + "Seconds", f"{s['seconds']:.1f}")
                put(name + "Cents", f"{100 * s['cost'] / s['runs']:.2f}")
                put(name + "Opening", f"{mean(map(opening, made)):.1f}")
                put(name + "CodeRuns", f"{mean(map(code_runs, made)):.1f}")
                put(name + "MedianInput", f"{median(measured(r, 'input') for r in made):,.0f}")
                put(name + "MedianSeconds", f"{median(measured(r, 'seconds') for r in made):.1f}")
                put(name + "MaxInput", f"{max(measured(r, 'input') for r in made):,.0f}")
                put(name + "MaxRequests", max(measured(r, "requests") for r in made))
                put(name + "LoadsSkill", sum(map(loads_skill, made)))
                failed = [r for r in made if not right(r)]
                put(name + "Errors", sum(r["result"]["error"] is not None for r in failed))
                put(name + "NoAnswer", sum(r["result"]["error"] is None and "<answer>" in why(r) for r in failed))
                put(name + "WrongValue", sum(r["result"]["error"] is None and "<answer>" not in why(r) for r in failed))
                put(name + "NoAnswerWithoutSkill", sum(r["result"]["error"] is None and "<answer>" in why(r) and not loads_skill(r) and not opens(r) for r in failed))
                if harness != config.baseline:
                    put(name + "RequestsSaved", f"{b['requests'] - s['requests']:.1f}")
                    put(name + "InputSaved", f"{b['input'] - s['input']:,.0f}")
                    put(name + "InputChange", change(s["input"], b["input"]))
                    put(name + "InputCut", f"{100 * (b['input'] - s['input']) / b['input']:.1f}")
                    put(name + "SecondsCut", f"{100 * (b['seconds'] - s['seconds']) / b['seconds']:.1f}")
                    theirs, ours = median(measured(r, "input") for r in base), median(measured(r, "input") for r in made)
                    put(name + "MedianInputCut", f"{100 * (theirs - ours) / theirs:.1f}")
                    theirs, ours = median(measured(r, "seconds") for r in base), median(measured(r, "seconds") for r in made)
                    put(name + "MedianSecondsCut", f"{100 * (theirs - ours) / theirs:.1f}")
                    put(name + "OutputCut", f"{100 * (b['output'] - s['output']) / b['output']:.1f}")
                    put(name + "CostCut", f"{100 * (b['cost'] / b['runs'] - s['cost'] / s['runs']) / (b['cost'] / b['runs']):.1f}")
                    put(name + "OutputChange", change(s["output"], b["output"]))
                    put(name + "SecondsChange", change(s["seconds"], b["seconds"]))
                    put(name + "CostChange", change(s["cost"] / s["runs"], b["cost"] / b["runs"]))
                    ours, theirs = by_case(made, "input"), by_case(base, "input")
                    put(name + "FewerInputCases", sum(ours[case] < theirs[case] for case in ours))
                    ours, theirs = by_case(made, "seconds"), by_case(base, "seconds")
                    put(name + "FasterCases", sum(ours[case] < theirs[case] for case in ours))
                    put(name + "Opens", f"{mean(map(opens, made)):.2f}")
            for measure in ("input", "seconds", "requests"):
                put(macro(harness, nick[model]) + f"Spread{measure.title()}", f"{spread(over(harness, model, None), measure):.1f}")
    # The tasks themselves: their cases, and the size of what a case starts with.
    for task in config.tasks:
        sizes = [sum((plugins.TASKS / task / stored).stat().st_size for _, stored in case.files) for case in plugins.use_cases(task)]
        put(macro(brief(task)) + "Cases", len(sizes))
        put(macro(brief(task)) + "SmallestStart", f"{min(sizes):,}")
        put(macro(brief(task)) + "LargestStart", f"{max(sizes):,}")
        put(macro(brief(task)) + "WithFiles", sum(size > 0 for size in sizes))
        put(macro(brief(task)) + "WithoutFiles", sum(size == 0 for size in sizes))
        put(macro(brief(task)) + "Relative", sum(case.relative for case in plugins.use_cases(task)))
        put(macro(brief(task)) + "SkillChars", f"{len(next((plugins.TASKS / task / 'skill').glob('*/SKILL.md')).read_text(encoding='utf-8')):,}")
    skills = [len(next((plugins.TASKS / task / "skill").glob("*/SKILL.md")).read_text(encoding="utf-8")) for task in config.tasks]
    put("SmallestSkillChars", f"{min(skills):,}")
    put("LargestSkillChars", f"{max(skills):,}")
    cases = [case for task in config.tasks for case in plugins.use_cases(task)]
    put("CasesWithoutFiles", sum(not case.files for case in cases))
    put("CasesWithSeveralFiles", sum(len(case.files) > 1 for case in cases))
    put("CasesRelative", sum(case.relative for case in cases))
    put("TotalTasks", len(config.tasks))
    put("TotalCases", sum(len(plugins.use_cases(task)) for task in config.tasks))
    put("TotalRuns", f"{len(every):,}")
    put("TotalCost", f"{sum(r['efficiency']['cost_usd'] for r in every):.2f}")
    reference = [r for harness in config.harnesses for model in config.models for r in over(harness, model, None)]
    put("TaskZeroRuns", f"{len(reference):,}")
    put("TaskZeroCost", f"{sum(r['efficiency']['cost_usd'] for r in reference if r['efficiency'] is not None):.2f}")
    put("TaskZeroUnrecorded", sum(r["efficiency"] is None for r in reference))
    for model in config.models:
        made = [r for harness in config.harnesses for r in over(harness, model, None)]
        failed = [r for r in made if not right(r)]
        put(macro("TaskZero", nick[model]) + "Runs", len(made))
        put(macro("TaskZero", nick[model]) + "Right", sum(map(right, made)))
        put(macro("TaskZero", nick[model]) + "Failed", len(failed))
        put(macro("TaskZero", nick[model]) + "NoAnswer", sum(r["result"]["error"] is None and "<answer>" in why(r) for r in failed))
        put(macro("TaskZero", nick[model]) + "Errors", sum(r["result"]["error"] is not None for r in failed))
        put(macro("TaskZero", nick[model]) + "RateLimited", sum("with 429:" in str(r["result"]["error"]) for r in failed))
        put(macro("TaskZero", nick[model]) + "TimedOut", sum("timed out" in str(r["result"]["error"]) for r in failed))
        put(macro("TaskZero", nick[model]) + "FailedWithoutSkill", sum(r["efficiency"] is not None and not loads_skill(r) for r in failed))
        put(macro("TaskZero", nick[model]) + "LoadsSkill", sum(r["efficiency"] is not None and loads_skill(r) for r in made))
    # What a baseline run took by how it ended: right, or with no answer block in its reply.
    for model in config.models:
        made = [r for r in over(config.baseline, model, None) if r["efficiency"] is not None]
        ended = {"Right": [r for r in made if right(r)], "NoAnswer": [r for r in made if r["result"]["error"] is None and not right(r) and "<answer>" in why(r)]}
        for how, those in ended.items():
            if those:
                put(macro(config.baseline, nick[model]) + how + "MeanInput", f"{mean(measured(r, 'input') for r in those):,.0f}")
                put(macro(config.baseline, nick[model]) + how + "MeanRequests", f"{mean(measured(r, 'requests') for r in those):.1f}")
    put("BenchmarkVersion", plugins.benchmark_version())
    # What the variants' tool server and the benchmark's config state.
    server = (ROOT / "harnesses" / config.variants[-1] / "case_server.py").read_text(encoding="utf-8")
    limit, total = re.search(r"^LIMIT, TOTAL = ([\d_]+), ([\d_]+)$", server, re.M).groups()
    put("ServerLines", len(server.splitlines()))
    put("FileLimit", f"{int(limit):,}")
    put("AllFilesLimit", f"{int(total):,}")
    put("RunTimeout", f"{float(re.search(r'^timeout: ([\d.]+)$', (ROOT / 'benchmark/config.yaml').read_text(encoding='utf-8'), re.M).group(1)):.0f}")
    for harness in compared:
        put(macro(harness) + "Version", tex(benchmark.harness_version(harness)))
    return "\n".join(lines) + "\n"


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and reference harness with the mean of each measurement over its runs and the
    runs right. Below it, every failed run: one line per model and harness, its cases grouped by the verifier's reason
    or the harness's error."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for model in config.models:
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']} & {s['seconds']:.1f} \\\\")
                reasons: dict[str, list[str]] = {}
                for r in made:
                    if not right(r):
                        # The verifiers word a reply with no answer block in two ways: one line for both.
                        reason = "the final reply has no <answer> block" if r["result"]["error"] is None and "<answer>" in why(r) else why(r)
                        # A refused request's error ends in the provider's JSON body: its status says enough.
                        reason = re.sub(r"(answered POST \S+ with \d+): \{.*", r"\1", reason, flags=re.S)
                        reasons.setdefault(reason if len(reason) <= 150 else reason[:150] + " ...", []).append(r["run"]["case"])
                listed = []
                for reason, cases in reasons.items():
                    named = [case + (f" ({cases.count(case)} runs)" if cases.count(case) > 1 else "") for case in sorted(set(cases))]
                    listed.append(f"case{'s' if len(named) > 1 else ''} {', '.join(named)}: {tex(reason)}")
                if listed:
                    failures.append(f"\\item \\textbf{{{tex(short(model))}, {tex(harness)}}} ({s['runs'] - s['right']} of {s['runs']} runs failed). " + "; ".join(listed) + ".")
            rows.append("\\midrule")
        parts += [
            # The heading and its table stay on one page.
            "\\par\\bigskip\\noindent\\begin{minipage}{\\linewidth}",
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small",
            "\\begin{tabular}{llrrrcr}\\toprule",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & Latency (s) \\\\\\midrule",
            *rows[:-1],
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\end{minipage}\\par\\smallskip",
            *(["{\\footnotesize\\sloppy\\noindent Failed runs, by model and harness:", "\\begin{itemize}\\setlength{\\itemsep}{1pt}\\setlength{\\parskip}{0pt}\\setlength{\\topsep}{2pt}", *failures, "\\end{itemize}}\n"]
              if failures else ["{\\footnotesize\\noindent Failed runs: none.\\par}\n"]),
        ]
    return "\n".join(parts)


def results(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per model: for each task and over all tasks, the baseline and each variant, with the mean of each
    measurement over its runs, the runs right and the change of input tokens and latency from the baseline."""
    parts = []
    for model in config.models:
        rows = []
        for task in [*config.tasks, None]:
            base = stats([r for t in config.tasks if task in (t, None) for r in grouped[t, config.baseline, model]])
            for harness in [config.baseline, *config.variants]:
                s = stats([r for t in config.tasks if task in (t, None) for r in grouped[t, harness, model]])
                against = ("", "") if harness == config.baseline else (change(s["input"], base["input"]) + "\\%", change(s["seconds"], base["seconds"]) + "\\%")
                rows.append(f"{tex(brief(task)) if task else 'all tasks'} & {tex(harness)} & {s['right']}/{s['runs']} & {s['requests']:.1f} & {s['input']:,.0f} & {against[0]} & {s['output']:,.0f} & {s['seconds']:.1f} & {against[1]} & {100 * s['cost'] / s['runs']:.2f} \\\\")
            rows.append("\\midrule")
        parts += [
            "\\par\\bigskip\\noindent\\begin{minipage}{\\linewidth}",
            f"\\paragraph{{{tex(short(model))}.}}",
            "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{3.5pt}",
            "\\begin{tabular}{llcrrrrrrr}\\toprule",
            "Task & Harness & Right & Requests & Input & vs.\\ base & Output & Latency (s) & vs.\\ base & Cost (\\textcent) \\\\\\midrule",
            *rows[:-1],
            "\\bottomrule\\end{tabular}\\end{center}",
            "\\end{minipage}\\par\\smallskip\n",
        ]
    return "\n".join(parts)


def figures(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """main_plot.pdf: model requests, input tokens and latency per run by task, a bar for the baseline and each variant,
    on the first model: the median over a task's runs, with its quartiles, which one long run cannot move.
    right_plot.pdf: the share of runs right by task on every model."""
    compared = [config.baseline, *config.variants]
    width = 0.8 / len(compared)

    def places(i: int) -> list[float]:
        return [t + (i - (len(compared) - 1) / 2) * width for t in range(len(config.tasks))]

    model = config.models[0]
    fig, axes = plt.subplots(3, 1, figsize=(7.4, 6.6), sharex=True)
    for axis, (label, measure) in zip(axes, (("Model requests per run", "requests"), ("Input tokens per run", "input"), ("Latency per run (s)", "seconds"))):
        for i, harness in enumerate(compared):
            made = [[measured(r, measure) for r in grouped[task, harness, model]] for task in config.tasks]
            middle = [median(v) for v in made]
            quarters = [quantiles(v, n=4) for v in made]
            axis.bar(places(i), middle, width, yerr=[[m - q[0] for m, q in zip(middle, quarters)], [q[2] - m for m, q in zip(middle, quarters)]], capsize=2, error_kw={"linewidth": 0.7}, label=harness)
        axis.set_ylabel(label, fontsize=8)
        axis.tick_params(labelsize=8)
    axes[-1].set_xticks(range(len(config.tasks)), [brief(task) for task in config.tasks], fontsize=7, rotation=25, ha="right")
    axes[0].legend(fontsize=8, ncol=len(compared), loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf")
    plt.close(fig)

    fig, axes = plt.subplots(len(config.models), 1, figsize=(7.4, 4.6), sharex=True, squeeze=False)
    for (axis,), model in zip(axes, config.models):
        for i, harness in enumerate(compared):
            made = [stats(grouped[task, harness, model]) for task in config.tasks]
            axis.bar(places(i), [100 * s["right"] / s["runs"] for s in made], width, label=harness)
        axis.set_ylabel(f"Runs right (%)\n{short(model)}", fontsize=8)
        axis.tick_params(labelsize=8)
    axes[-1][0].set_xticks(range(len(config.tasks)), [brief(task) for task in config.tasks], fontsize=7, rotation=25, ha="right")
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, fontsize=8, ncol=len(compared), loc="upper center", frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(HERE / "right_plot.pdf")
    plt.close(fig)


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    (HERE / "results.tex").write_text(results(config, grouped), encoding="utf-8")
    figures(config, grouped)
    print(f"wrote numbers.tex, task0.tex, results.tex, main_plot.pdf and right_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
