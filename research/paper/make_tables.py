"""The paper's numbers and tables, from the repo: research/paper/tables/.

    uv run research/paper/make_tables.py

numbers.tex holds every number the text states, as a macro, from submissions/, tasks/, benchmark/ and its configs, and
the current runs in outputs/: those of their task's current code and the benchmark's current version (plugins.task_code_hash,
plugins.benchmark_version). efficiency.tex is each harness's mean efficiency per run; difficulty.tex sorts the cases into
levels by the tool calls codex made on them and gives each harness's share right at each level. harnesses.tex is what each
harness is and does by default, from the runs' transcript.json and its code; versions.tex is each harness's version, for the
appendix; model.tex is the model, how every harness reaches it and the time limit of each run; entry_types.tex is the
transcript's entry types (run.ENTRY_TYPES) by group, each with its meaning (MEANING).
"""

import json
import re
import statistics
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parents[2]
TABLES = Path(__file__).resolve().parent / "tables"
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import run  # noqa: E402

# Each harness's product name, from its installed package's metadata: the npm package.json of claude, codex and dsh
# (benchmark/harnesses-npm/) and of pi (benchmark/pi-runner/), and hermes-agent's Python package metadata.
NAME = {"claude": "Claude Code", "codex": "Codex CLI", "hermes": "Hermes Agent", "pi": "Pi", "dsh": "DeepSeek Harness"}
# Whether each harness compacts its context by asking a model to summarize it, from its code as the Background describes: Claude
# Code's compact prompt in its binary, codex core/src/tasks/compact.rs, hermes agent/context_compressor.py, pi dist/core/compaction
# and dsh dsh-compaction-basic.
COMPACTS = {"claude": True, "codex": True, "hermes": True, "pi": True, "dsh": True}

# What each transcript entry type holds, from run.py's Transcript docstring and entries() and the runners' notes in harnesses.py.
COLOR = {"setup": "DAE8FC", "model": "FFF2CC", "tool": "D5E8D4", "injected": "E1D5E7", "event": "EEEEEE"}
GROUP = {"setup": "Setup", "model": "Model", "tool": "Tool", "injected": "Injected", "event": "Event"}
MEANING = {
    "system_prompt": "The system prompt we give",
    "system_prompt_modified_by_harness": "The system prompt the harness actually sent, when it differs",
    "tool_definitions": "The tools the harness offers the model",
    "user_prompt": "The user prompt of the use case",
    "user_prompt_modified_by_harness": "The user prompt as the harness sent it, when it differs",
    "assistant_reasoning": "The reasoning the model writes",
    "assistant_message": "A message the model writes",
    "assistant_tool_call": "A tool call the model makes",
    "tool_result": "The output of a tool, as the harness reports it",
    "tool_result_modified_by_harness": "A tool result as the harness sent it, when it differs",
    "injected_system_message_by_harness": "A whole system message the harness adds",
    "injected_user_message_by_harness": "A whole user message the harness adds",
    "injected_developer_message_by_harness": "A whole developer message the harness adds",
    "injected_text_in_user_message_by_harness": "Text the harness adds inside a user message",
    "injected_text_in_tool_result_by_harness": "Text the harness adds around a tool result",
    "harness_error": "An error the harness reports",
    "harness_retry": "A model request the harness sends again",
    "context_compaction": "The harness compacts its context",
}

# A case's level: the first whose bound its mean number of codex tool calls is at most.
LEVELS = (("Easy", 2), ("Medium", 4), ("Hard", None))


def number(name: str, value) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}\n"


def counts() -> dict[str, object]:
    submissions = sorted(path.name for path in (ROOT / "submissions").iterdir() if path.is_dir())
    sources = json.loads((ROOT / "submissions/sources.json").read_text())
    if sorted(sources) != submissions:
        raise ValueError("submissions/sources.json does not name exactly the folders in submissions/")
    # A made task holds use-cases/; its student account is the owner of its submission's repo.
    tasks = [path.name for path in (ROOT / "tasks").iterdir() if path.is_dir() and any(path.glob("use-cases/*.json"))]
    cases = [len(list((ROOT / "tasks" / task).glob("use-cases/*.json"))) for task in tasks]
    return {
        "NumTasks": len(tasks),
        "NumCases": sum(cases),
        "NumAccounts": len({sources[task]["repo"].split("/")[3].lower() for task in tasks}),
    }


def settings() -> dict[str, object]:
    sweep = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())
    return {
        **{f"{harness.capitalize()}Version": run.harness_version(harness) for harness in sweep["harnesses"]},
        "Harnesses": len(sweep["harnesses"]),
        "MaxParallel": sweep["max_parallel"],
        "EntryTypes": len(run.ENTRY_TYPES),
    }


def model() -> str:
    """The model, how every harness reaches it and the time limit of each run, from config.yaml and sweep.yaml."""
    config = yaml.safe_load((ROOT / "benchmark/config.yaml").read_text())
    sweep = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())
    if len(sweep["models"]) != 1:
        raise ValueError("benchmark/sweep.yaml does not name exactly one model")
    # The provider's precision for the model, as config.yaml's comment on the provider records it.
    precision = re.search(r"at the model's (\w+)", (ROOT / "benchmark/config.yaml").read_text())
    if precision is None:
        raise ValueError("benchmark/config.yaml does not record the provider's precision")
    openrouter = config["openrouter > run.OpenRouter"]
    if urlparse(openrouter["base_url"]).hostname != "openrouter.ai":
        raise ValueError("benchmark/config.yaml does not reach the model through openrouter.ai")
    prices = config["prices > dict[run.Model, run.Prices]"][sweep["models"][0]]
    rows = [
        ["Model", sweep["models"][0].replace("_", "\\_")],
        ["API", "OpenRouter"],
        ["Provider", openrouter["provider"].capitalize()],
        ["Precision", precision.group(1).upper()],
        ["Context window (tokens)", thousands(config["context_window"])],
        ["Output limit (tokens)", thousands(config["max_output_tokens"])],
        ["Reasoning effort", config["reasoning_effort"].capitalize()],
        ["Time limit per run (seconds)", f"{config['timeout']:g}"],
        ["Price per million input tokens", f"\\${prices['input']:.2f}"],
        ["Price per million cached input tokens", f"\\${prices['cached_input']:.2f}"],
        ["Price per million output tokens", f"\\${prices['output']:.2f}"],
    ]
    return tabular("ll", ["Setting & Value \\\\"], rows)


def current_runs() -> list[dict]:
    """The result.json of every run in outputs/ of its task's current code and the benchmark's current version
    (plugins.benchmark_version), with its run folder under "folder"."""
    version = plugins.benchmark_version()
    tasks: dict[str, str] = {}
    results = []
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text())
        task = result["run"]["task"]
        if task not in tasks:
            tasks[task] = plugins.task_code_hash(task) if (plugins.TASKS / task / "use-cases").is_dir() else ""
        if result["run"]["task_code_hash"] == tasks[task] and result["run"]["benchmark_version"] == version:
            results.append(result | {"folder": path.parent})
    if not results:
        raise ValueError("outputs/ holds no run of the current task code and benchmark version")
    return results


def thousands(value: float) -> str:
    return f"{value:,.0f}".replace(",", "{,}")


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def percent_right(results: list[dict]) -> str:
    """The share of the runs whose verifier judged the workspace correct; a run that errored before a check is wrong."""
    return f"{100 * mean(r['result']['check'] is not None and r['result']['check']['correct'] for r in results):.1f}"


def tabular(columns: str, head: list[str], rows: list[list[str]]) -> str:
    lines = [f"\\begin{{tabular}}{{{columns}}}", "\\toprule", *head, "\\midrule"]
    lines += [" & ".join(row) + " \\\\" for row in rows]
    return "\n".join([*lines, "\\bottomrule", "\\end{tabular}"]) + "\n"


def means(results: list[dict]) -> dict[str, float]:
    """The runs' share right in percent and their mean seconds, calls, tokens in thousands and cost in US cents per run."""
    spent = [r["efficiency"] for r in results]
    row = {"accuracy": float(percent_right(results))}
    row |= {key: mean(e["seconds"][key] for e in spent) for key in ("total", "model", "tools", "overhead")}
    row |= {key: mean(e[key] for e in spent) for key in ("model_calls", "tool_calls")}
    row |= {key: mean(e["tokens"][key] for e in spent) / 1000 for key in ("input", "cached_input", "output")}
    return row | {"cost": 100 * mean(e["cost_usd"] for e in spent)}


def efficiency(harnesses: list[str], rows: dict[str, dict[str, float]], runs: dict[str, int]) -> str:
    """One row per harness: its runs, share right, and its mean seconds, calls, tokens and cost per run (means)."""
    keys = ("total", "model", "tools", "overhead", "model_calls", "tool_calls", "input", "cached_input", "output")
    table = []
    for harness in harnesses:
        row = rows[harness]
        table.append([NAME[harness], str(runs[harness]), f"{row['accuracy']:.1f}", *(f"{row[key]:.1f}" for key in keys), f"{row['cost']:.2f}"])
    head = [
        " & & & \\multicolumn{4}{c}{Seconds} & \\multicolumn{2}{c}{Calls} & \\multicolumn{3}{c}{Tokens (thousands)} & \\\\",
        "\\cmidrule(lr){4-7} \\cmidrule(lr){8-9} \\cmidrule(lr){10-12}",
        "Harness & Runs & Accuracy (\\%) & Total & Model & Tools & Overhead & Model & Tool & Input & Cached & Output & Cost (\\textcent) \\\\",
    ]
    return tabular("lrrrrrrrrrrrr", head, table)


def findings(rows: dict[str, dict[str, float]]) -> dict[str, str]:
    """The numbers the Experimental Results state, each from the means of efficiency.tex at the precision the table shows."""
    shown = {h: {k: round(v, 2 if k == "cost" else 1) for k, v in row.items()} for h, row in rows.items()}

    def by(key: str) -> list[str]:
        return sorted(shown, key=lambda h: shown[h][key])

    accuracy, calls, tokens, cost = by("accuracy"), by("model_calls"), by("input"), by("cost")
    middle = [shown[h]["accuracy"] for h in accuracy[1:-1]]
    others = [h for h in shown if h != calls[-1]]
    cached = [100 * row["cached_input"] / row["input"] for row in rows.values()]
    return {
        "BestAccuracy": f"{shown[accuracy[-1]]['accuracy']:.1f}",
        "WorstAccuracy": f"{shown[accuracy[0]]['accuracy']:.1f}",
        "AccuracySpread": f"{shown[accuracy[-1]]['accuracy'] - shown[accuracy[0]]['accuracy']:.1f}",
        "MiddleAccuracySpread": f"{max(middle) - min(middle):.1f}",
        "FastestSeconds": f"{min(row['total'] for row in shown.values()):.1f}",
        "SlowestSeconds": f"{max(row['total'] for row in shown.values()):.1f}",
        "MinModelShare": f"{min(100 * row['model'] / row['total'] for row in rows.values()):.0f}",
        "MaxToolsOverheadSeconds": f"{max(row['tools'] + row['overhead'] for row in rows.values()):.1f}",
        "MostModelCalls": f"{shown[calls[-1]]['model_calls']:.1f}",
        "MostToolCalls": f"{shown[calls[-1]]['tool_calls']:.1f}",
        "OtherModelCalls": f"{max(shown[h]['model_calls'] for h in others):.1f}",
        "OtherToolCalls": f"{max(shown[h]['tool_calls'] for h in others):.1f}",
        "MostInput": f"{shown[tokens[-1]]['input']:.1f}",
        "NextInput": f"{shown[tokens[-2]]['input']:.1f}",
        "MinCachedShare": f"{min(cached):.0f}",
        "MaxCachedShare": f"{max(cached):.0f}",
        "CheapestCost": f"{shown[cost[0]]['cost']:.2f}",
        "DearestCost": f"{shown[cost[-1]]['cost']:.2f}",
    }


def behavior(harnesses: list[str], results: list[dict]) -> str:
    """One row per harness: its name, the tools it offers by default (the first tool_definitions
    entry of each run's transcript.json, median over runs), a check if any run's sent system prompt differs from config.yaml's
    (a system_prompt_modified_by_harness entry), a check if any run has an injected entry, and whether it compacts (COMPACTS)."""
    rows = []
    for harness in harnesses:
        tools, changed, injected = [], False, False
        for r in results:
            if r["run"]["harness"] != harness:
                continue
            entries = json.loads((r["folder"] / "transcript.json").read_text())["entries"]
            sent = [e for e in entries if e["type"] == "tool_definitions"]
            if sent:
                tools.append(len(sent[0]["content"]))
            changed |= any(e["type"] == "system_prompt_modified_by_harness" for e in entries)
            injected |= any(run.ENTRY_TYPES[e["type"]] == "injected" for e in entries)
        rows.append([NAME[harness], f"{statistics.median(tools):g}", yes(changed), yes(injected), yes(COMPACTS[harness])])
    head = ["Harness & Number of default tools & Injected system prompt & Injected messages & Compaction \\\\"]
    return tabular("@{}lcccc@{}", head, rows)


def yes(value: bool) -> str:
    return "\\checkmark" if value else "--"


def versions(harnesses: list[str]) -> str:
    """One row per harness: its name and the exact version a run installs (the version macros of numbers.tex)."""
    rows = [[NAME[harness], f"\\{harness.capitalize()}Version{{}}"] for harness in harnesses]
    return tabular("ll", ["Harness & Version \\\\"], rows)


def difficulty(harnesses: list[str], results: list[dict]) -> tuple[str, dict[str, object]]:
    """Each case codex ran, at the level of its mean codex tool calls; one row per level with each harness's share right."""
    calls: dict[tuple[str, str], list[int]] = {}
    for r in results:
        if r["run"]["harness"] == "codex":
            calls.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r["efficiency"]["tool_calls"])
    level = {case: next(name for name, bound in LEVELS if bound is None or mean(made) <= bound) for case, made in calls.items()}
    rows, numbers, low = [], {"NumCodexCases": len(level), "EasyBound": LEVELS[0][1], "MediumBound": LEVELS[1][1]}, None
    for name, bound in LEVELS:
        cases = [case for case in level if level[case] == name]
        span = f"$\\leq${bound}" if low is None else f"$\\geq${low + 1}" if bound is None else f"{low + 1}--{bound}"
        row = [f"{name} ({span})", str(len(cases))]
        for harness in harnesses:
            row.append(percent_right([r for r in results if r["run"]["harness"] == harness and level.get((r["run"]["task"], r["run"]["case"])) == name]))
        rows.append(row)
        numbers[f"Num{name}Cases"] = len(cases)
        low = bound
    # How many points each harness's accuracy on the hard cases lies below its accuracy on the easy ones.
    drops = [float(easy) - float(hard) for easy, hard in zip(rows[0][2:], rows[-1][2:])]
    numbers |= {"MinHardDrop": f"{min(drops):.1f}", "MaxHardDrop": f"{max(drops):.1f}"}
    head = [
        f" & & \\multicolumn{{{len(harnesses)}}}{{c}}{{Accuracy (\\%)}} \\\\",
        f"\\cmidrule(lr){{3-{2 + len(harnesses)}}}",
        "Level & \\shortstack{Use\\\\cases} & " + " & ".join(f"\\shortstack{{{NAME[harness].replace(' ', '\\\\')}}}" for harness in harnesses) + " \\\\",
    ]
    return tabular("lr" + "r" * len(harnesses), head, rows), numbers


def entry_types() -> str:
    """One row per entry type of run.ENTRY_TYPES, in its order: its name and MEANING, beside its group's label, which spans
    the group's rows on the group's colour (COLOR, the folder figure's palette)."""
    missing = set(run.ENTRY_TYPES) - set(MEANING)
    if missing:
        raise ValueError(f"MEANING has no description for {sorted(missing)}")
    groups: dict[str, list[str]] = {}
    for kind, group in run.ENTRY_TYPES.items():
        groups.setdefault(group, []).append(kind)
    lines = [f"\\definecolor{{entry{group}}}{{HTML}}{{{COLOR[group]}}}" for group in groups]
    lines += ["\\renewcommand{\\arraystretch}{1.2}", "\\begin{tabularx}{\\textwidth}{l@{\\hspace{0.8em}}lX@{}}", "\\toprule",
              "\\textbf{Group} & \\textbf{Entry type} & \\textbf{What it records} \\\\", "\\midrule"]
    for i, (group, kinds) in enumerate(groups.items()):
        if i:
            lines.append("\\cmidrule[0.3pt]{2-3}")
        for j, kind in enumerate(kinds):
            label = f"\\multirow{{-{len(kinds)}}}{{*}}{{{GROUP[group]}}}" if j == len(kinds) - 1 else ""
            name = kind.replace("_", "\\_")
            lines.append(f"\\cellcolor{{entry{group}}}{label} & {{\\fontsize{{7.5}}{{9}}\\selectfont\\ttfamily {name}}} & {MEANING[kind]} \\\\")
    return "\n".join([*lines, "\\bottomrule", "\\end{tabularx}"]) + "\n"


def main() -> None:
    TABLES.mkdir(exist_ok=True)
    harnesses = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())["harnesses"]
    results = current_runs()
    difficulty_table, difficulty_numbers = difficulty(harnesses, results)
    behavior_table = behavior(harnesses, results)
    rows = {harness: means([r for r in results if r["run"]["harness"] == harness]) for harness in harnesses}
    runs = {harness: sum(r["run"]["harness"] == harness for r in results) for harness in harnesses}
    numbers = counts() | settings() | {"NumRuns": thousands(len(results))} | difficulty_numbers | findings(rows)
    header = "% Generated by make_tables.py from the repo; do not edit.\n"
    (TABLES / "numbers.tex").write_text(header + "".join(number(name, value) for name, value in numbers.items()))
    (TABLES / "efficiency.tex").write_text(header + efficiency(harnesses, rows, runs))
    (TABLES / "difficulty.tex").write_text(header + difficulty_table)
    (TABLES / "harnesses.tex").write_text(header + behavior_table)
    (TABLES / "versions.tex").write_text(header + versions(harnesses))
    (TABLES / "model.tex").write_text(header + model())
    (TABLES / "entry_types.tex").write_text(header + entry_types())
    for name, value in numbers.items():
        print(f"{name} = {value}")


if __name__ == "__main__":
    main()
