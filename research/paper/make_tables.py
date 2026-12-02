"""The paper's numbers and tables, from the repo: research/paper/tables/.

    uv run research/paper/make_tables.py

numbers.tex holds every number the text states, as a macro, from submissions/, tasks/, benchmark/ and its configs, and
the current runs in outputs/: those of their task's current code and the benchmark's current version (plugins.task_code_hash,
plugins.benchmark_version). efficiency.tex is each harness's mean efficiency per run; difficulty.tex sorts the cases into
levels by the tool calls codex made on them and gives each harness's share right at each level. harnesses.tex is what each
harness is, its version as a footnote, and what it sent the model, from the runs' transcript.json; model.tex is the model and
how every harness reaches it.
"""

import json
import re
import statistics
import string
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parents[2]
TABLES = Path(__file__).resolve().parent / "tables"
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import run  # noqa: E402

# Each harness's product name and what it is, from its installed package's metadata: the npm package.json of claude, codex
# and dsh (benchmark/harnesses-npm/) and of pi (benchmark/pi-runner/), and hermes-agent's Python package metadata.
NAME = {"claude": "Claude Code", "codex": "Codex CLI", "hermes": "Hermes Agent", "pi": "Pi", "dsh": "DeepSeek Harness"}
WHAT = {
    "claude": "Terminal agent by Anthropic",
    "codex": "Local coding agent by OpenAI",
    "hermes": "Self-improving agent by Nous Research",
    "pi": "Coding agent CLI by Mario Zechner",
    "dsh": "Harness CLI by DeepSeek",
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
    multi = [count for count in cases if count > 1]
    return {
        "NumTasks": len(tasks),
        "NumCases": sum(cases),
        "NumSingleCaseTasks": cases.count(1),
        "NumMultiCaseTasks": len(multi),
        "MinMultiCases": min(multi),
        "MaxMultiCases": max(multi),
        "NumAccounts": len({sources[task]["repo"].split("/")[3].lower() for task in tasks}),
    }


def settings() -> dict[str, object]:
    config = yaml.safe_load((ROOT / "benchmark/config.yaml").read_text())
    sweep = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())
    return {
        **{f"{harness.capitalize()}Version": run.harness_version(harness) for harness in sweep["harnesses"]},
        "Harnesses": len(sweep["harnesses"]),
        "MaxParallel": sweep["max_parallel"],
        "Timeout": f"{config['timeout']:g}",
        "GivenSystemWords": len(config["system_prompt"].split()),
        "EntryTypes": len(run.ENTRY_TYPES),
    }


def model() -> str:
    """The model and how every harness reaches it, from config.yaml and sweep.yaml."""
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
        ["Input price", f"\\${prices['input']:g}"],
        ["Cached input price", f"\\${prices['cached_input']:g}"],
        ["Output price", f"\\${prices['output']:g}"],
    ]
    return tabular("lr", ["Setting & Value \\\\"], rows)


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
    """The share of the runs whose verifier accepted the answer; a run that errored before a check is wrong."""
    return f"{100 * mean(r['result']['check'] is not None and r['result']['check']['correct'] for r in results):.1f}"


def tabular(columns: str, head: list[str], rows: list[list[str]]) -> str:
    lines = [f"\\begin{{tabular}}{{{columns}}}", "\\toprule", *head, "\\midrule"]
    lines += [" & ".join(row) + " \\\\" for row in rows]
    return "\n".join([*lines, "\\bottomrule", "\\end{tabular}"]) + "\n"


def efficiency(harnesses: list[str], results: list[dict]) -> str:
    """One row per harness: its runs, share right, and its mean seconds, calls, tokens and cost per run."""
    rows = []
    for harness in harnesses:
        mine = [r for r in results if r["run"]["harness"] == harness]
        spent = [r["efficiency"] for r in mine]
        row = [NAME[harness], str(len(mine)), percent_right(mine)]
        row += [f"{mean(e['seconds'][key] for e in spent):.1f}" for key in ("total", "model", "tools", "overhead")]
        row += [f"{mean(e[key] for e in spent):.1f}" for key in ("model_calls", "tool_calls")]
        row += [f"{mean(e['tokens'][key] for e in spent) / 1000:.1f}" for key in ("input", "cached_input", "output")]
        row.append(f"{100 * mean(e['cost_usd'] for e in spent):.2f}")
        rows.append(row)
    head = [
        " & & & \\multicolumn{4}{c}{Seconds} & \\multicolumn{2}{c}{Calls} & \\multicolumn{3}{c}{Tokens (thousands)} & \\\\",
        "\\cmidrule(lr){4-7} \\cmidrule(lr){8-9} \\cmidrule(lr){10-12}",
        "Harness & Runs & Right (\\%) & Total & Model & Tools & Overhead & Model & Tool & Input & Cached & Output & Cost (\\textcent) \\\\",
    ]
    return tabular("lrrrrrrrrrrrr", head, rows)


def behavior(harnesses: list[str], results: list[dict]) -> tuple[str, dict[str, object]]:
    """One row per harness, from each run's transcript.json: what it is, its version as a footnote, the tools it sent the
    model (the first tool_definitions entry's, median over runs), the share of runs whose sent system prompt differs from
    config.yaml's (a system_prompt_modified_by_harness entry), the median words of the first system prompt it sent, and the
    share of runs with an injected entry and the mean injected entries and words per run. The footnotes, marked by letter,
    follow the table, so they stay with it wherever it floats. Also the claude, pi, dsh and hermes Words cells as
    ClaudeSystemWords, PiSystemWords, DshSystemWords and HermesSystemWords."""
    rows, notes, numbers = [], [], {}
    for index, harness in enumerate(harnesses):
        mark = string.ascii_lowercase[index]
        tools, changed, words, injected = [], [], [], []
        for r in results:
            if r["run"]["harness"] != harness:
                continue
            entries = json.loads((r["folder"] / "transcript.json").read_text())["entries"]
            sent = [e for e in entries if e["type"] == "tool_definitions"]
            if sent:
                tools.append(len(sent[0]["content"]))
                modified = [e["content"] for e in entries if e["type"] == "system_prompt_modified_by_harness"]
                changed.append(bool(modified))
                words.append(len((modified or [e["content"] for e in entries if e["type"] == "system_prompt"])[0].split()))
            injected.append([len(e["content"].split()) for e in entries if run.ENTRY_TYPES[e["type"]] == "injected"])
        row = [f"{NAME[harness]}\\textsuperscript{{{mark}}}", WHAT[harness], f"{statistics.median(tools):g}", f"{100 * mean(changed):.0f}", thousands(statistics.median(words))]
        row += [f"{100 * mean(bool(made) for made in injected):.0f}", f"{mean(len(made) for made in injected):.1f}", thousands(mean(sum(made) for made in injected))]
        rows.append(row)
        if harness in ("claude", "pi", "dsh", "hermes"):
            numbers[f"{harness.capitalize()}SystemWords"] = row[4]
        notes.append(f"\\textsuperscript{{{mark}}}{NAME[harness]} \\{harness.capitalize()}Version{{}}")
    head = [
        " & & Tools offered & \\multicolumn{2}{c}{System prompt sent} & \\multicolumn{3}{c}{Injected context} \\\\",
        "\\cmidrule(lr){3-3} \\cmidrule(lr){4-5} \\cmidrule(lr){6-8}",
        "Harness & What it is & Count & Changed (\\%) & Words & Runs (\\%) & Entries/run & Words/run \\\\",
    ]
    return tabular("llrrrrrr", head, rows) + "\n\\smallskip{\\footnotesize " + " \\quad ".join(notes) + "}\n", numbers


def difficulty(harnesses: list[str], results: list[dict]) -> tuple[str, dict[str, object]]:
    """Each case codex ran, at the level of its mean codex tool calls; one row per level with each harness's share right."""
    calls: dict[tuple[str, str], list[int]] = {}
    for r in results:
        if r["run"]["harness"] == "codex":
            calls.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r["efficiency"]["tool_calls"])
    level = {case: next(name for name, bound in LEVELS if bound is None or mean(made) <= bound) for case, made in calls.items()}
    rows, numbers, low = [], {"NumCodexCases": len(level)}, None
    for name, bound in LEVELS:
        cases = [case for case in level if level[case] == name]
        span = f"$\\leq${bound}" if low is None else f"$\\geq${low + 1}" if bound is None else f"{low + 1}--{bound}"
        row = [f"{name} ({span})", str(len(cases))]
        for harness in harnesses:
            row.append(percent_right([r for r in results if r["run"]["harness"] == harness and level.get((r["run"]["task"], r["run"]["case"])) == name]))
        rows.append(row)
        numbers[f"Num{name}Cases"] = len(cases)
        low = bound
    head = [
        f" & & \\multicolumn{{{len(harnesses)}}}{{c}}{{Right (\\%)}} \\\\",
        f"\\cmidrule(lr){{3-{2 + len(harnesses)}}}",
        "Level & \\shortstack{Use\\\\cases} & " + " & ".join(f"\\shortstack{{{NAME[harness].replace(' ', '\\\\')}}}" for harness in harnesses) + " \\\\",
    ]
    return tabular("lr" + "r" * len(harnesses), head, rows), numbers


def main() -> None:
    TABLES.mkdir(exist_ok=True)
    harnesses = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())["harnesses"]
    results = current_runs()
    difficulty_table, difficulty_numbers = difficulty(harnesses, results)
    behavior_table, behavior_numbers = behavior(harnesses, results)
    per_harness = {sum(r["run"]["harness"] == harness for r in results) for harness in harnesses}
    if len(per_harness) != 1:
        raise ValueError(f"harnesses have different run counts: {per_harness}")
    numbers = counts() | settings() | {"NumRuns": len(results), "NumHarnessRuns": per_harness.pop()} | difficulty_numbers | behavior_numbers
    header = "% Generated by make_tables.py from the repo; do not edit.\n"
    (TABLES / "numbers.tex").write_text(header + "".join(number(name, value) for name, value in numbers.items()))
    (TABLES / "efficiency.tex").write_text(header + efficiency(harnesses, results))
    (TABLES / "difficulty.tex").write_text(header + difficulty_table)
    (TABLES / "harnesses.tex").write_text(header + behavior_table)
    (TABLES / "model.tex").write_text(header + model())
    for name, value in numbers.items():
        print(f"{name} = {value}")


if __name__ == "__main__":
    main()
