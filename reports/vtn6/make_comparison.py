"""The comparison of data-query with its base, pi, and the completeness of Task 0, from the runs in outputs/.

    uv run --with matplotlib reports/vtn6/make_comparison.py

For each model in report.yaml, it writes beside it:

- comparison.tex: a table per model, per task and harness: the runs right and the mean and standard deviation over the
  task's runs of tool calls, model calls, input tokens and seconds, and the cost (and in macros, the runs that called
  the query tool and those that opened the skill);
- stats.tex: a table per model of the paired comparison by case: the mean over cases of data-query's per-case mean
  minus pi's, for model calls and seconds, with a 95% bootstrap confidence interval (10,000 resamples of the cases,
  seed 0), and the cases where data-query got more runs right (wins), fewer (losses) or as many (ties), with the
  two-sided p-value of an exact sign test on wins against losses;
- completeness.tex: every reference harness and model of Task 0 (dsh included, though report.yaml leaves it out of
  the Task 0 tables): its run folders, the runs that finished with a result, right or not, those that ended in a
  harness error, and those that stopped with setup_error.txt and no result;
- calls_plot.pdf: on the first model, per task, each harness's mean model calls and seconds per run, a variant's bar
  with its paired 95% interval (the stats.tex interval of its difference, placed around its own mean);
- difficulty.tex: each task's level by the course rule, from the mean tool calls of Codex's Task 0 run on each case
  on the first model;
- comparison_numbers.tex: a macro for every number the text states, and the line count of the largest case file;
- system_prompt_<variant>.tex: each data-query version's whole system prompt, as its first run's transcript records
  it, and quoted_<name>.tex: each prompts/<name>.txt, the prompts the report quotes; both as typewriter text, line by
  line, with LaTeX's special characters escaped.

Each data-query version compared with pi is a variant in VARIANTS: its harness (data-query, or data-query-v2 for
the prompt changed after the first version's Qwen results), its version, and the tag its files and macros carry (none
for the first). Its tables are comparison<tag>.tex and stats<tag>.tex.

A run counts when it is of its task's current code and the benchmark's current version, as in make_numbers.py, whose
helpers it uses (hence matplotlib); pi's when it is of pi's current version, and data-query's when it is of a
variant's version. Every case needs at least 3 runs on each
harness and model, or the script fails naming it, and only its first 3 by start time count, so both harnesses have the
same runs per case (pi's Qwen runs for Task 0 and for the comparison overlapped, which gave some cases more).
"""

import json
import random
import sys
from math import comb
from pathlib import Path
from statistics import mean, pstdev

from slimconfig import load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(HERE))

import plugins  # noqa: E402
import run as bench  # noqa: E402
from make_numbers import ReportConfig, macro, short, tex  # noqa: E402

VARIANTS = [("data-query", "1.8.0+11eec434", ""), ("data-query-v2", "1.8.0+bf58bb4c", "_v2")]
TASK0 = ["claude", "codex", "hermes", "pi", "dsh"]
REPEATS = 3
RESAMPLES = 10_000
MEASURES = {"tools": lambda r: r["efficiency"]["tool_calls"], "calls": lambda r: r["efficiency"]["model_calls"],
            "input": lambda r: r["efficiency"]["tokens"]["input"], "seconds": lambda r: r["efficiency"]["seconds"]["total"]}


def folders(config: ReportConfig) -> list[tuple[str, str, str, Path]]:
    """Every run folder of a task's current code and the benchmark's current version: its task, harness, model
    (as in the folder's name) and path."""
    version, found = plugins.benchmark_version(), []
    for task in config.tasks:
        prefix = f"task-{task}--task-code-hash-{plugins.task_code_hash(task)}--benchmark-version-{version}--case-"
        for folder in sorted((ROOT / "outputs").glob(prefix + "*")):
            harness, rest = folder.name.split("--harness-", 1)[1].split("--harness-version-", 1)
            found.append((task, harness, rest.split("--model-", 1)[1].split("--", 1)[0], folder))
    return found


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[list[dict]]]:
    """Per task, harness (pi or a variant's name) and model, each case's first REPEATS runs."""
    names = {("pi", bench.harness_version("pi")): "pi"} | {(name, version): name for name, version, _ in VARIANTS}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for _, harness, _, folder in folders(config):
        if harness in {name for name, _ in names} and (folder / "result.json").is_file():
            result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
            run = result["run"]
            if (harness, run["harness_version"]) in names:
                result["folder"] = folder
                found.setdefault((run["task"], run["case"], names[harness, run["harness_version"]], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[list[dict]]] = {}
    for task in config.tasks:
        for harness in names.values():
            for model in config.models:
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    made = found.get((task, case.id, harness, model), [])
                    if len(made) < REPEATS:
                        raise SystemExit(f"outputs/ has {len(made)} current runs of {task} case {case.id} on {harness} and {model}, not {REPEATS}")
                    grouped[task, harness, model].append(sorted(made, key=lambda r: r["run"]["started_at"])[:REPEATS])
    return grouped


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def timed_out(result: dict) -> bool:
    return (result["result"]["error"] or "").startswith("timed out")


def tool_calls(result: dict) -> list[dict]:
    """The run's tool calls, by its transcript: each one's name and arguments."""
    entries = json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    return [e["content"] for e in entries if e["type"] == "assistant_tool_call"]


def queried(result: dict) -> bool:
    """Whether the run called the data-query tool."""
    return any(call["name"] == "mcp__data_query__query" for call in tool_calls(result))


def read_skill(result: dict) -> bool:
    """Whether the run opened the task's skill (its SKILL.md, with any tool)."""
    return any("SKILL.md" in json.dumps(call["arguments"]) for call in tool_calls(result))


def stats(results: list[dict]) -> dict[str, float]:
    s = {"runs": len(results), "queried": sum(map(queried, results)), "skill": sum(map(read_skill, results)), "right": sum(map(right, results)), "cost": sum(r["efficiency"]["cost_usd"] for r in results),
         "noanswer": sum("has no <answer>" in ((r["result"]["check"] or {}).get("reason") or "") for r in results),
         "timeouts": sum(map(timed_out, results))}
    for name, value in MEASURES.items():
        s[name], s[name + "sd"] = mean(map(value, results)), pstdev(map(value, results))
    return s


def change(base: float, new: float) -> str:
    """The change from base to new, in percent of base, as a whole number with no sign."""
    return f"{abs(100 * (new - base) / base):.0f}"


def paired(base: list[list[dict]], new: list[list[dict]]) -> dict[str, float]:
    """The paired comparison over cases (see the module's docstring), new against base."""
    out: dict[str, float] = {"cases": len(base)}
    rng = random.Random(0)
    for name in ("calls", "seconds"):
        diffs = [mean(map(MEASURES[name], n)) - mean(map(MEASURES[name], b)) for b, n in zip(base, new)]
        means = sorted(mean(rng.choices(diffs, k=len(diffs))) for _ in range(RESAMPLES))
        out[name], out[name + "low"], out[name + "high"] = mean(diffs), means[int(0.025 * RESAMPLES)], means[int(0.975 * RESAMPLES) - 1]
    rights = [(sum(map(right, b)), sum(map(right, n))) for b, n in zip(base, new)]
    out["wins"], out["losses"] = sum(n > b for b, n in rights), sum(n < b for b, n in rights)
    out["ties"] = len(rights) - out["wins"] - out["losses"]
    k, total = min(out["wins"], out["losses"]), out["wins"] + out["losses"]
    out["p"] = min(1.0, 2 * sum(comb(total, i) for i in range(k + 1)) / 2**total) if total else 1.0
    return out


def completeness(config: ReportConfig) -> tuple[list[str], list[str]]:
    """Task 0's cells: the table's rows and their macros."""
    counts: dict[tuple[str, str], dict[str, int]] = {}
    for _, harness, model, folder in folders(config):
        if harness not in TASK0:
            continue
        c = counts.setdefault((model, harness), dict.fromkeys(("folders", "finished", "right", "errors", "timeouts", "setup"), 0))
        c["folders"] += 1
        if (folder / "result.json").is_file():
            result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
            c["finished"] += 1
            c["right"] += right(result)
            c["errors"] += result["result"]["error"] is not None
            c["timeouts"] += timed_out(result)
        elif (folder / "setup_error.txt").is_file():
            c["setup"] += 1
    rows, lines = [], []
    for model in config.models:
        for harness in TASK0:
            c = counts[model.replace("/", "_"), harness]
            rows.append(f"{tex(short(model))} & {harness} & {c['folders']} & {c['finished']} & {c['right']} & {c['finished'] - c['right'] - c['errors']} & "
                        f"{c['errors']} & {c['setup']} \\\\")
            lines += [f"\\newcommand{{\\{macro('Cell', harness, short(model))}{k.capitalize()}}}{{{v}}}" for k, v in c.items()]
    table = ["\\begin{center}\\small", "\\begin{tabular}{llrrrrrr}\\toprule",
             "Model & Harness & Runs & Finished & Right & Wrong & Error & Setup failure \\\\\\midrule",
             *rows, "\\bottomrule\\end{tabular}\\end{center}\n"]
    return table, lines


def difficulty(config: ReportConfig) -> tuple[list[str], list[str]]:
    """Each task's level by the course rule (final-project.md): the mean tool calls over its cases of Codex's Task 0
    run on the first (default) model, easy at 2 or fewer, medium above 2 up to 4, hard above 4. Its table and macros."""
    model, found = config.models[0].replace("/", "_"), {}
    for task, harness, folder_model, folder in folders(config):
        if harness == "codex" and folder_model == model and (folder / "result.json").is_file():
            result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
            found.setdefault((task, result["run"]["case"]), []).append(result)
    rows, lines = [], []
    for task in config.tasks:
        calls = []
        for case in plugins.use_cases(task):
            if not (made := found.get((task, case.id))):
                raise SystemExit(f"outputs/ has no current Codex run of {task} case {case.id} on {config.models[0]}")
            calls.append(min(made, key=lambda r: r["run"]["started_at"])["efficiency"]["tool_calls"])
        average = mean(calls)
        level = "easy" if average <= 2 else "medium" if average <= 4 else "hard"
        label = task.removeprefix("triage-")
        rows.append(f"{tex(label)} & {len(calls)} & {average:.1f} & {level} \\\\")
        key = macro("Level", label)
        lines += [f"\\newcommand{{\\{key}Cases}}{{{len(calls)}}}", f"\\newcommand{{\\{key}Tools}}{{{average:.1f}}}", f"\\newcommand{{\\{key}Level}}{{{level}}}"]
    table = ["\\begin{center}\\small", "\\begin{tabular}{lrrl}\\toprule", "Task & Cases & Mean tool calls & Level \\\\\\midrule",
             *rows, "\\bottomrule\\end{tabular}\\end{center}\n"]
    return table, lines


def quote(text: str) -> str:
    """Text as typewriter lines, its special characters escaped, an empty line a small gap."""
    def escape(line: str) -> str:
        line = line.replace("\\", "\x00").replace("~", "\x01").replace("^", "\x02")
        return tex(line).replace("\x00", "\\textbackslash{}").replace("\x01", "\\textasciitilde{}").replace("\x02", "\\textasciicircum{}")
    lines = ["\\smallskip" if not line.strip() else "\\noindent " + escape(line) + "\\par" for line in text.strip("\n").split("\n")]
    return "{\\small\\ttfamily\\raggedright\n" + "\n".join(lines) + "\n}\n"


def variant(config: ReportConfig, grouped: dict, name: str, tag: str) -> tuple[list[str], list[str], list[str]]:
    """A variant against pi: its comparison table, its tests table and their macros (pi's with the first variant's)."""
    parts, tests, lines = [], [], []
    for model in config.models:
        rows, test_rows = [], []
        for task in [*config.tasks, "all"]:
            label = task.removeprefix("triage-")
            for harness in ("pi", name):
                s = stats([r for t in config.tasks if task in ("all", t) for case in grouped[t, harness, model] for r in case])
                rows.append(f"{tex(label) if harness == 'pi' else ''} & {tex(harness)} & {s['right']}/{s['runs']} & {s['tools']:.2f} & "
                            f"{s['calls']:.2f} $\\pm$ {s['callssd']:.2f} & {s['input']:,.0f} & {s['seconds']:.1f} $\\pm$ {s['secondssd']:.1f} & \\${s['cost']:.3f} \\\\")
                if harness == "pi" and tag:
                    continue
                key = macro("Cmp", harness, label, short(model))
                lines += [f"\\newcommand{{\\{key}{k.capitalize()}}}{{{v}}}" for k, v in {
                    "runs": s["runs"], "queried": s["queried"], "skill": s["skill"], "right": s["right"], "noanswer": s["noanswer"], "timeouts": s["timeouts"], "tools": f"{s['tools']:.2f}", "calls": f"{s['calls']:.2f}",
                    "input": f"{s['input']:,.0f}", "seconds": f"{s['seconds']:.1f}", "cost": f"{s['cost']:.2f}"}.items()]
            base, new = ([case for t in config.tasks if task in ("all", t) for case in grouped[t, harness, model]] for harness in ("pi", name))
            b, n = stats([r for case in base for r in case]), stats([r for case in new for r in case])
            key = macro("Cmp", "change" + tag, label, short(model))
            lines += [f"\\newcommand{{\\{key}{k.capitalize()}}}{{{change(b[k], n[k])}}}" for k in ("tools", "calls", "input", "seconds", "cost")]
            p = paired(base, new)
            test_rows.append(f"{tex(label)} & {p['cases']} & ${p['calls']:+.2f}$ & $[{p['callslow']:+.2f}, {p['callshigh']:+.2f}]$ & ${p['seconds']:+.1f}$ & "
                             f"$[{p['secondslow']:+.1f}, {p['secondshigh']:+.1f}]$ & {p['wins']}/{p['losses']}/{p['ties']} & {p['p']:.3f} \\\\")
            key = macro("Stat" + tag, label, short(model))
            lines += [f"\\newcommand{{\\{key}{k.capitalize()}}}{{{v}}}" for k, v in {
                "cases": p["cases"], "calls": f"{p['calls']:+.2f}", "callslow": f"{p['callslow']:+.2f}", "callshigh": f"{p['callshigh']:+.2f}",
                "seconds": f"{p['seconds']:+.1f}", "secondslow": f"{p['secondslow']:+.1f}", "secondshigh": f"{p['secondshigh']:+.1f}",
                "wins": p["wins"], "losses": p["losses"], "ties": p["ties"], "p": f"{p['p']:.3f}"}.items()]
            if task == config.tasks[-1]:
                rows.append("\\midrule")
                test_rows.append("\\midrule")
        parts += [f"\\paragraph{{{tex(short(model))}.}}", "\\begin{center}\\footnotesize", "\\begin{tabular}{llrrrrrr}\\toprule",
                  "Task & Harness & Right & Tool calls & Model calls & Input tokens & Seconds & Cost \\\\\\midrule",
                  *rows, "\\bottomrule\\end{tabular}\\end{center}\n"]
        tests += [f"\\paragraph{{{tex(short(model))}.}}", "\\begin{center}\\footnotesize", "\\begin{tabular}{lrrcrcrr}\\toprule",
                  "Task & Cases & $\\Delta$ model calls & 95\\% CI & $\\Delta$ seconds & 95\\% CI & W/L/T & Sign $p$ \\\\\\midrule",
                  *test_rows, "\\bottomrule\\end{tabular}\\end{center}\n"]
    return parts, tests, lines


def figure(config: ReportConfig, grouped: dict) -> None:
    """calls_plot.pdf: on the first model, per task, the mean model calls and seconds per run of pi and each variant,
    a variant's bar with its paired 95% interval around pi's mean."""
    import matplotlib.pyplot as plt

    model, harnesses = config.models[0], ["pi", *(name for name, _, _ in VARIANTS)]
    colors, width = ["#2a78d6", "#eb6834", "#1baf7a"], 0.8 / len(harnesses)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for ax, name, label in zip(axes, ("calls", "seconds"), ("Mean model calls per run", "Mean seconds per run")):
        for i, harness in enumerate(harnesses):
            xs = [t + (i - (len(harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
            means = [mean(MEASURES[name](r) for case in grouped[task, harness, model] for r in case) for task in config.tasks]
            errors = None
            if harness != "pi":
                tests = [paired(grouped[task, "pi", model], grouped[task, harness, model]) for task in config.tasks]
                errors = [[p[name] - p[name + "low"] for p in tests], [p[name + "high"] - p[name] for p in tests]]
            ax.bar(xs, means, width * 0.92, color=colors[i], label=harness, yerr=errors, capsize=2, error_kw={"elinewidth": 1})
        ax.set_xticks(range(len(config.tasks)), [t.removeprefix("triage-") for t in config.tasks], rotation=20, fontsize=8)
        ax.set_title(label, fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.3)
        ax.set_axisbelow(True)
    axes[0].legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "calls_plot.pdf")


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    figure(config, grouped)
    table, lines = completeness(config)
    levels, more = difficulty(config)
    lines += more
    (HERE / "difficulty.tex").write_text("\n".join(levels), encoding="utf-8")
    for name, version, tag in VARIANTS:
        parts, tests, more = variant(config, grouped, name, tag)
        lines += more
        (HERE / f"comparison{tag}.tex").write_text("\n".join(parts), encoding="utf-8")
        (HERE / f"stats{tag}.tex").write_text("\n".join(tests), encoding="utf-8")
        first = min((r for t in config.tasks for m in config.models for case in grouped[t, name, m] for r in case), key=lambda r: r["run"]["started_at"])
        entries = json.loads((first["folder"] / "transcript.json").read_text(encoding="utf-8"))["entries"]
        (HERE / f"system_prompt{tag or '_v1'}.tex").write_text(quote(next(e["content"] for e in entries if e["type"] == "system_prompt")), encoding="utf-8")
    for path in sorted((HERE / "prompts").glob("*.txt")):
        (HERE / f"quoted_{path.stem}.tex").write_text(quote(path.read_text(encoding="utf-8")), encoding="utf-8")
    largest = max(sum(1 for _ in path.open("rb")) for task in config.tasks for path in (ROOT / "tasks" / task / "use-cases" / "files").rglob("*") if path.is_file())
    lines.append(f"\\newcommand{{\\LargestFileLines}}{{{largest:,}}}")
    (HERE / "completeness.tex").write_text("\n".join(table), encoding="utf-8")
    (HERE / "comparison_numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote the comparison, tests, completeness, prompt and number files in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
