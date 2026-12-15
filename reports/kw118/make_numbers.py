"""The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/kw118/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
each reported count), task0.tex, pilot.tex, comparison.tex and main_plot.pdf. Task 0 uses the first observation
of each case on each reference and model. The comparison uses three fresh observations per arm on model one.
The tasks named kw118-* were run on one member's machine and the others on the second member's, so every table
and macro is given per task and per member's set as well as over all tasks.
"""

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
from run import Model, RunConfig, harness_version, variant  # noqa: E402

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
    special = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
               "<": r"\textless{}", ">": r"\textgreater{}", "→": r"$\rightarrow$"}
    return "".join(special.get(c, "\\" + c if c in "&%$#_{}" else c) for c in text)


def short(model: str) -> str:
    return model.split("/")[-1]


Groups = dict[tuple[str, str, str], list[dict]]
REPEATS = 3
# How each task is named in the comparison's rows, the figure and the macros.
NAMES = {
    "kw118-cache-trace": "Cache", "kw118-disk-schedule": "Disk", "kw118-hamming-recover": "Hamming",
    "kw118-ipv4-header": "IPv4", "kw118-page-translate": "Page", "duplicate-bridge-scorer": "Bridge",
    "group-stage-standings": "Standings", "nutrition-facts-label": "Nutrition", "spreadsheet-recalc": "Spreadsheet",
    "stoich-yield": "Stoichiometry",
}
# The members' sets, each run on its member's own machine: (row label, macro prefix, whether a task belongs).
SETS = [
    ("kw118 set", "SetKw", lambda task: task.startswith("kw118-")),
    ("fy27 set", "SetFy", lambda task: not task.startswith("kw118-")),
    ("All", "All", lambda task: True),
]


def runs(config: ReportConfig) -> tuple[Groups, Groups]:
    """Partition the current versions by case and time, rejecting incomplete or ambiguous groups."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    versions = {name: harness_version(name) for name in config.harnesses}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if (run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]
                and versions.get(run["harness"]) == run["harness_version"]):
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: Groups = {}
    paired: Groups = {}
    variant = config.harnesses[-1]
    for task in config.tasks:
        for harness in config.harnesses:
            for model in config.models[:1] if harness == variant else config.models:
                key = task, harness, model
                explore = harness != variant
                compare = harness in ("codex", variant) and model == config.models[0]
                expected = int(explore) + REPEATS * int(compare)
                for case in plugins.use_cases(task):
                    made = found.get((task, case.id, harness, model), [])
                    if len(made) != expected:
                        raise SystemExit(f"{key} case {case.id} has {len(made)} current runs, expected {expected}")
                    made.sort(key=lambda r: r["run"]["started_at"])
                    if explore:
                        grouped.setdefault(key, []).append(made[0])
                    if compare:
                        paired.setdefault(key, []).extend(made[-REPEATS:])
    return grouped, paired


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    outcome = result["result"]
    if outcome["error"] is not None:
        api = re.fullmatch(r"OpenRouter answered POST (\S+) with (\d+): (.*)", outcome["error"])
        if api:
            path, status, body = api.groups()
            try:
                payload = json.loads(body)
                return f"OpenRouter POST {path} returned HTTP {status} ({payload['metadata']['provider_name']}, {payload['error']['error_type']})."
            except (ValueError, KeyError, TypeError):
                return f"OpenRouter POST {path} returned HTTP {status}."
        return outcome["error"] if len(outcome["error"]) <= 300 else outcome["error"][:300] + " ..."
    reason = outcome["check"]["reason"]
    # For long disk paths, show the first differing stop and both lengths.
    paths = re.fullmatch(r"the answer says '(\w+) path: ([\d, ]+)', not '(\w+) path: ([\d, ]+)'", reason)
    if not paths:
        return reason
    given, path, wanted, reference = paths.groups()
    if given != wanted:
        return f"Policy order. Received {given} where {wanted} was required."
    got, expected = path.split(", "), reference.split(", ")
    if got == expected[1:]:
        return f"{given} is missing one leading occurrence of cylinder {expected[0]}."
    for index, (a, b) in enumerate(zip(got, expected), 1):
        if a != b:
            return f"{given} entry {index} was {a}, expected {b}. Received {len(got)} of {len(expected)} entries."
    return reason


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
        "model": mean(r["efficiency"]["seconds"]["model"] for r in results),
        "tools": mean(r["efficiency"]["seconds"]["tools"] for r in results),
        "overhead": mean(r["efficiency"]["seconds"]["overhead"] for r in results),
        "tool_calls": mean(r["efficiency"]["tool_calls"] for r in results),
        "spread": stdev(r["efficiency"]["seconds"]["total"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def arms(config: ReportConfig, paired: Groups):
    """Each task, then each member's set and all tasks, equally weighted, keeping repetitions of each case
    together: (row label, macro prefix, arm label, its runs)."""
    rows = [(NAMES[task], macro(NAMES[task]), [task]) for task in config.tasks]
    rows += [(name, prefix, [task for task in config.tasks if belongs(task)]) for name, prefix, belongs in SETS]
    for name, prefix, tasks in rows:
        for harness, label in [("codex", "Codex"), (config.harnesses[-1], "Batch")]:
            made = [r for t in tasks for r in paired[t, harness, config.models[0]]]
            yield name, prefix, label, made


def is_set(name: str) -> bool:
    return any(name == row for row, _, _ in SETS)


def numbers(config: ReportConfig, grouped: Groups, paired: Groups) -> str:
    ref = [r for group in grouped.values() for r in group]
    settings = load_config(RunConfig, [str(ROOT / "benchmark/config.yaml")])
    models = []
    for model in config.models:
        route = settings.models[Model(model)]
        tag = short(model).split("-")[-1]
        models.append(f"{tag} & {tex(model)} & {tex(route.provider)} & {route.max_output_tokens:,} " + r"\\")
    values = {
        "ReferenceRuns": f"{len(ref):,}",
        "ReferenceRight": sum(map(right, ref)),
        "ReferenceErrors": sum(r["result"]["error"] is not None for r in ref),
        "ReferenceCost": f"{sum(r['efficiency']['cost_usd'] for r in ref):.4f}",
        "ModelRows": "\n".join(models),
        "PromptAddition": tex(variant(config.harnesses[-1])["system_prompt"]),
        "FormalRuns": sum(map(len, paired.values())),
        "Cases": sum(len(plugins.use_cases(t)) for t in config.tasks),
        "Trials": REPEATS,
        "BenchmarkVersion": plugins.benchmark_version(),
        "CodexVersion": harness_version("codex"),
        "BatchVersion": harness_version(config.harnesses[-1]),
    }
    for _, prefix, belongs in SETS[:2]:
        mine = [r for (task, _, _), group in grouped.items() if belongs(task) for r in group]
        values[prefix + "ReferenceRuns"] = len(mine)
        values[prefix + "ReferenceRight"] = sum(map(right, mine))
        values[prefix + "ReferenceCost"] = f"{sum(r['efficiency']['cost_usd'] for r in mine):.4f}"
        values[prefix + "Cases"] = sum(len(plugins.use_cases(t)) for t in config.tasks if belongs(t))
    largest = max((r for (_, h, _), group in paired.items() if h == "codex" for r in group),
                  key=lambda r: r["efficiency"]["tokens"]["input"])
    values["PeakTask"] = NAMES[largest["run"]["task"]]
    values["PeakCase"] = largest["run"]["case"]
    values["PeakTools"] = largest["efficiency"]["tool_calls"]
    values["PeakInput"] = f"{largest['efficiency']['tokens']['input']:,}"
    for name, prefix, label, made in arms(config, paired):
        s = stats(made)
        prefix += label
        values[prefix + "Pass"] = f"{s['right']}/{s['runs']}"
        values[prefix + "Tools"] = f"{s['tool_calls']:.2f}"
        values[prefix + "Input"] = f"{s['input']:,.0f}"
        values[prefix + "Output"] = f"{s['output']:,.0f}"
        values[prefix + "Cost"] = f"{s['cost']:.4f}"
        values[prefix + "Seconds"] = f"{s['seconds']:.2f}"
        if is_set(name):
            values[prefix + "Uncached"] = f"{s['input'] - s['cached']:,.0f}"
            subset = [r for r in made if any(r["run"][k] != largest["run"][k] for k in ("task", "case"))]
            values[prefix + "Subset"] = f"{stats(subset)['input']:,.0f}"
    return "".join(f"\\newcommand{{\\{key}}}{{{value}}}\n" for key, value in values.items())


def pilot(config: ReportConfig, grouped: Groups) -> str:
    rows = [
        r"\subsection*{Codex pilot on the final tasks}",
        r"\small\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrl@{}}\toprule",
        r"Task & Task hash & Tools per case & Right & Difficulty \\\midrule",
    ]
    for task in config.tasks:
        made = grouped[task, "codex", config.models[0]]
        s = stats(made)
        level = "Easy" if s["tool_calls"] <= 2 else "Medium" if s["tool_calls"] <= 4 else "Hard"
        rows.append(f"{tex(task)} & {made[0]['run']['task_code_hash']} & {s['tool_calls']:.1f} & {s['right']}/{s['runs']} & {level} " + r"\\")
    rows.append(r"\bottomrule\end{tabular*}\normalsize")
    return "\n".join(rows) + "\n"


def task0(config: ReportConfig, grouped: Groups) -> str:
    """Print per-task measurements and group only failures with the same case and exact reason."""
    parts = []
    new_page = True
    for task in config.tasks:
        failures = {}
        parts += [
            (r"\clearpage" if new_page else r"\par\medskip") + r"\subsection*{" + tex(task) + "}",
            r"\small\noindent\textbf{Means per case.} Input includes cached tokens. Time in seconds. Right counts exact answers.",
            r"\begin{center}\setlength{\tabcolsep}{3.6pt}\sffamily\footnotesize",
            r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrrrrrrrr@{}}\toprule",
            r"Model & Harness & Cached & Input & Output & Right & Total & SD & API & Tools & Other & USD \\\midrule",
        ]
        for model in config.models:
            tag = short(model).split("-")[-1]
            for harness in config.harnesses[:-1]:
                made = grouped[task, harness, model]
                s = stats(made)
                parts.append(
                    f"{tag} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['runs']}"
                    f" & {s['seconds']:.2f} & {s['spread']:.2f} & {s['model']:.2f} & {s['tools']:.2f} & {s['overhead']:.2f} & {s['cost']:.3f} " + r"\\"
                )
                for r in made:
                    if not right(r):
                        failures.setdefault((r["run"]["case"], why(r)), {}).setdefault(tag, []).append(harness)
            parts.append(r"\addlinespace")
        parts += [
            r"\bottomrule\end{tabular*}\end{center}",
            r"\noindent\footnotesize SD describes total time across cases. Other is residual overhead. USD is the row total.",
        ]
        new_page = bool(failures)
        if failures:
            parts += [
                r"\subsubsection*{Failed runs}",
                r"\begin{longtable}{@{}l>{\RaggedRight}p{.30\linewidth}>{\RaggedRight\arraybackslash}p{.59\linewidth}@{}}\toprule",
                r"Case & Model and runner & First mismatch or execution error \\\midrule\endhead",
                r"\bottomrule\endfoot",
            ]
            for (case, reason), arms in sorted(failures.items()):
                labels = [tag + " " + ", ".join(names) for tag, names in arms.items()]
                parts.append(case + " & " + r"\newline ".join(map(tex, labels)) + " & " + tex(reason) + r" \\[2pt]")
            parts.append(r"\end{longtable}")
        else:
            parts.append(r"\par\textbf{All final answers passed.}")
        parts.append(r"\normalsize")
    return "\n".join(parts) + "\n"


def comparison(config: ReportConfig, paired: Groups) -> str:
    primary = [
        r"\subsection*{Answer quality and model usage}",
        r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrrrrrr@{}}\toprule",
        r"Task & Arm & Right & By repeat & Tools & Tool SD & Input & Input SD & Cached & Output \\\midrule",
    ]
    timing = [
        r"\subsection*{Time and charges}",
        r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrrrrr@{}}\toprule",
        r"Task & Arm & Requests & Total & SD & API & Tools & Other & USD \\\midrule",
    ]
    for name, _, label, made in arms(config, paired):
        s = stats(made)
        trials = [stats(made[i::REPEATS]) for i in range(REPEATS)]
        if label == "Codex" and name == SETS[0][0]:
            primary.append(r"\midrule")
            timing.append(r"\midrule")
        counts = ", ".join(str(t["right"]) for t in trials)
        tools_sd = stdev(t["tool_calls"] for t in trials)
        input_sd = stdev(t["input"] for t in trials)
        requests = mean(r["efficiency"]["model_calls"] for r in made)
        row = f"{name if label == 'Codex' else ''} & {label}"
        primary.append(
            f"{row} & {s['right']}/{s['runs']} & {counts} & {s['tool_calls']:.2f} & {tools_sd:.2f}"
            f" & {s['input']:,.0f} & {input_sd:,.0f} & {s['cached']:,.0f} & {s['output']:,.0f} " + r"\\"
        )
        timing.append(
            f"{row} & {requests:.2f} & {s['seconds']:.2f} & {s['spread']:.2f} & {s['model']:.2f}"
            f" & {s['tools']:.2f} & {s['overhead']:.2f} & {s['cost']:.4f} " + r"\\"
        )
    start = r"\begingroup\sffamily\footnotesize\setlength{\tabcolsep}{3pt}"
    end = r"\bottomrule\end{tabular*}\endgroup"
    return "\n".join([start, *primary, end, start, *timing, end, ""])


def figure(config: ReportConfig, paired: Groups) -> None:
    """Show the range of the three repeat means for every task and arm."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 0.7 + 0.235 * len(config.tasks)), sharey=True, layout="constrained")
    tasks = []
    for name, _, label, made in arms(config, paired):
        if is_set(name):
            continue
        if label == "Codex":
            tasks.append(name)
        y = len(tasks) - 1 + (-0.15 if label == "Codex" else 0.15)
        color = "#163554" if label == "Codex" else "#008579"
        trials = [stats(made[i::REPEATS]) for i in range(REPEATS)]
        for ax, field in zip(axes, ["input", "tool_calls"]):
            readings = [t[field] for t in trials]
            ax.hlines(y, min(readings), max(readings), color=color, linewidth=2)
            ax.scatter(mean(readings), y, color=color, marker="o" if label == "Codex" else "D", s=24,
                       label=label if len(tasks) == 1 else None, zorder=3)
    axes[0].set_yticks(range(len(tasks)), tasks)
    axes[0].xaxis.set_major_formatter("{x:,.0f}")
    axes[0].invert_yaxis()
    for ax, title in zip(axes, ["Input tokens per answer", "Tool calls per answer"]):
        ax.set_xlabel(title, color="#163554", fontsize=9)
        ax.tick_params(length=0, labelsize=8)
        ax.grid(axis="x", color="#dce3e6", linewidth=.7)
        ax.spines[:].set_visible(False)
        ax.set_xlim(left=0)
        ax.set_axisbelow(True)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncols=2, fontsize=8, frameon=False)
    fig.savefig(HERE / "main_plot.pdf")
    plt.close(fig)


def main(config: ReportConfig) -> None:
    grouped, paired = runs(config)
    (HERE / "pilot.tex").write_text(pilot(config, grouped), encoding="utf-8")
    (HERE / "numbers.tex").write_text(numbers(config, grouped, paired), encoding="utf-8")
    (HERE / "task0.tex").write_text(task0(config, grouped), encoding="utf-8")
    (HERE / "comparison.tex").write_text(comparison(config, paired), encoding="utf-8")
    figure(config, paired)
    print(f"wrote tables, macros and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
