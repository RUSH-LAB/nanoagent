"""The paper's numbers and tables, from the repo: research/paper/tables/.

    uv run research/paper/make_tables.py

numbers.tex holds every number the text states, as a macro: first those of submissions/, tasks/, benchmark/ and its configs,
then those of the current runs in outputs/, the runs of HARNESS on sweep.yaml's model of their task's current code and the
benchmark's current version (plugins.task_code_hash, plugins.benchmark_version), one per use case. model.tex is the model,
the harness, how it reaches the model and the time limit of each run; entry_types.tex is the transcript's entry types
(run.ENTRY_TYPES) by group, each with its meaning (MEANING); categories.tex counts the tasks of each category of
categories.yaml; drops.tex counts the dropped submissions of submissions/invalid.json by category, and the duplicates of
submissions/duplicates.json, each credited to its author and merged into the kept task it names, are counted apart. From the runs,
difficulty.tex counts the tasks at each level of the mean tool calls HARNESS made over their use cases, with its mean model
time, cost and accuracy per run on them, and hardness.tex gives each category's tasks at each level and its accuracy. The
Example macros are the expected rows of the running example (EXAMPLE), computed by its verifier, and the metrics of its run.
Until outputs/ holds one current run per use case, the run part fails, after the repo's tables are written.
"""

import json
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parents[2]
TABLES = Path(__file__).resolve().parent / "tables"
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import run  # noqa: E402

# The one harness of the experiments, Codex CLI.
HARNESS = "codex"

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

# The running example: the task and use case whose expected rows the paper quotes and whose run's metrics it states.
EXAMPLE = {"task": "grade-calculator", "case": "004"}
# How many of the example's expected rows the text quotes, first to last.
EXAMPLE_ROWS = 3

# A task's level: the first whose bound the mean number of tool calls HARNESS made over its use cases is at most.
LEVELS = (("Easy", 2), ("Medium", 4), ("Hard", None))


def number(name: str, value) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}\n"


def tasks() -> list[str]:
    return sorted(path.name for path in (ROOT / "tasks").iterdir() if path.is_dir())


def counts() -> dict[str, object]:
    """The tasks and use cases, and the submissions they came from: every submission in submissions/ is exactly one of a task
    in tasks/, a drop in invalid.json or a duplicate in duplicates.json, whose kept task is in tasks/, and a task with no
    submission is one we wrote."""
    submissions = sorted(path.name for path in (ROOT / "submissions").iterdir() if path.is_dir())
    sources = json.loads((ROOT / "submissions/sources.json").read_text())
    if sorted(sources) != submissions:
        raise ValueError("submissions/sources.json does not name exactly the folders in submissions/")
    dropped = json.loads((ROOT / "submissions/invalid.json").read_text())
    duplicates = json.loads((ROOT / "submissions/duplicates.json").read_text())
    made = tasks()
    if overlap := sorted((set(dropped) & set(made)) | (set(duplicates) & set(made)) | (set(dropped) & set(duplicates))):
        raise ValueError(f"submissions in more than one of tasks/, invalid.json and duplicates.json: {overlap}")
    if unsorted := sorted(set(submissions) - set(made) - set(dropped) - set(duplicates)):
        raise ValueError(f"submissions in none of tasks/, invalid.json and duplicates.json: {unsorted}")
    if unknown := sorted((set(dropped) | set(duplicates)) - set(submissions)):
        raise ValueError(f"invalid.json or duplicates.json names what submissions/ does not hold: {unknown}")
    if orphans := sorted(name for name, value in duplicates.items() if value["kept"] not in made):
        raise ValueError(f"duplicates.json keeps a task that tasks/ does not hold for {orphans}")
    cases = [case for task in made for case in plugins.use_cases(task)]
    if any(len(plugins.use_cases(task)) != 5 for task in made):
        raise ValueError("a task does not have exactly five use cases")
    student = [task for task in made if task in sources]
    work = [case for case in cases if case.relative and ">work" in case.prompt + "".join(
        (plugins.TASKS / case.plugin / path).read_text(encoding="utf-8") for _, path in case.files)]
    return {
        "NumTasks": len(made),
        "NumCases": thousands(len(cases)),
        "NumSubmissions": len(submissions),
        "NumDropped": len(dropped),
        "NumDuplicates": len(duplicates),
        # The duplicates that book a flight under one more organization's travel policy, each named <org>-flight-...
        "NumFlightDuplicates": len([name for name in duplicates if "-flight-" in name]),
        "NumStudentTasks": len(student),
        "NumOwnTasks": len(made) - len(student),
        "NumSubmitters": len({source["repo"].split("/")[3].lower() for source in sources.values()}),
        "NumAccounts": len({sources[task]["repo"].split("/")[3].lower() for task in student}),
        "NumFileCases": len([case for case in cases if case.files]),
        "NumRelativeCases": len([case for case in cases if case.relative]),
        "NumRelativeTasks": len({case.plugin for case in cases if case.relative}),
        "NumWorkCases": len(work),
        "NumLiveCases": len([case for case in cases if case.hosts]),
        "NumLiveTasks": len({case.plugin for case in cases if case.hosts}),
        "NumLiveHosts": len({host for case in cases for host in case.hosts}),
        "NumToolTasks": len([task for task in made if any((plugins.TASKS / task / "skill").glob("*/tools/*"))]),
    }


def settings() -> dict[str, object]:
    return {
        "Model": model_name().replace("_", "\\_"),
        "CodexVersion": run.harness_version(HARNESS),
        "BenchmarkVersion": plugins.benchmark_version(),
        "EntryTypes": len(run.ENTRY_TYPES),
        "MaxParallel": yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())["max_parallel"],
        "TimeLimit": f"{yaml.safe_load((ROOT / 'benchmark/config.yaml').read_text())['timeout']:g}",
        "EasyBound": LEVELS[0][1],
        "MediumBound": LEVELS[1][1],
    }


def model_name() -> str:
    sweep = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())
    if len(sweep["models"]) != 1:
        raise ValueError("benchmark/sweep.yaml does not name exactly one model")
    return sweep["models"][0]


def model() -> str:
    """The model, the harness, how it reaches the model and the time limit of each run, from config.yaml and sweep.yaml."""
    text = (ROOT / "benchmark/config.yaml").read_text()
    config = yaml.safe_load(text)
    openrouter = config["openrouter > run.OpenRouter"]
    if urlparse(openrouter["base_url"]).hostname != "openrouter.ai":
        raise ValueError("benchmark/config.yaml does not reach the model through openrouter.ai")
    settings = config["models > dict[run.Model, run.ModelSettings]"][model_name()]
    # The provider's precision for the model, as config.yaml's comment on its entry records it: (Nebius, fp4: ...).
    precision = re.search(rf"\({settings['provider']}, (\w+):", text, re.I)
    if precision is None:
        raise ValueError("benchmark/config.yaml does not record the provider's precision")
    prices = settings["prices > run.Prices"]
    rows = [
        ["Model", model_name().replace("_", "\\_")],
        ["Harness", "Codex CLI \\CodexVersion{}"],
        ["API", "OpenRouter"],
        ["Provider", settings["provider"].capitalize()],
        ["Precision", precision.group(1).upper()],
        ["Context window (tokens)", thousands(settings["context_window"])],
        ["Output limit (tokens)", thousands(settings["max_output_tokens"])],
        ["Reasoning effort", config["reasoning_effort"].capitalize()],
        ["Time limit per run (seconds)", f"{config['timeout']:g}"],
        ["Price per million input tokens", f"\\${prices['input']:.2f}"],
        ["Price per million cached input tokens", f"\\${prices['cached_input']:.3f}"],
        ["Price per million output tokens", f"\\${prices['output']:.2f}"],
    ]
    return tabular("ll", ["Setting & Value \\\\"], rows)


def thousands(value: float) -> str:
    return f"{value:,.0f}".replace(",", "{,}")


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def tabular(columns: str, head: list[str], rows: list[list[str]]) -> str:
    lines = [f"\\begin{{tabular}}{{{columns}}}", "\\toprule", *head, "\\midrule"]
    lines += [" & ".join(row) + " \\\\" for row in rows]
    return "\n".join([*lines, "\\bottomrule", "\\end{tabular}"]) + "\n"


def category_of() -> dict[str, str]:
    """categories.yaml, which names every task in tasks/ exactly once."""
    category = yaml.safe_load((Path(__file__).resolve().parent / "categories.yaml").read_text())
    made = set(tasks())
    if set(category) != made:
        raise ValueError(f"categories.yaml misses {sorted(made - set(category))} and names unknown {sorted(set(category) - made)}")
    return category


def ranked(names) -> list[tuple[str, int]]:
    """Each distinct name and how often it occurs, most first, ties by name."""
    count: dict[str, int] = {}
    for name in names:
        count[name] = count.get(name, 0) + 1
    return sorted(count.items(), key=lambda item: (-item[1], item[0]))


def categories() -> tuple[str, dict[str, object]]:
    """One row per category with its number of tasks, most tasks first."""
    rows = ranked(category_of().values())
    return tabular("@{}lr@{}", ["Category & Tasks \\\\"], [[name, str(n)] for name, n in rows]), {"NumCategories": len(rows)}


def drops() -> tuple[str, dict[str, object]]:
    """One row per category of submissions/invalid.json with its number of dropped submissions, most first."""
    dropped = json.loads((ROOT / "submissions/invalid.json").read_text())
    if any(value["valid"] is not False for value in dropped.values()):
        raise ValueError("invalid.json lists a submission that is not marked invalid")
    rows = ranked(value["category"] for value in dropped.values())
    table = tabular("@{}lr@{}", ["Reason & Submissions \\\\"], [[name[0].upper() + name[1:], str(n)] for name, n in rows])
    return table, {"NumDropCategories": len(rows)}


def example_rows() -> dict[str, object]:
    """The running example's expected rows, computed by its verifier in its task's env/ as a run computes them (review.py)."""
    [case] = [case for case in plugins.use_cases(EXAMPLE["task"]) if case.id == EXAMPLE["case"]]
    with tempfile.TemporaryDirectory() as scratch:
        environment = Path(scratch) / "venv"
        plugins.env_sync(case.env, environment, offline=False)
        expected = plugins.judge(plugins.TASKS / case.plugin / case.verifier, environment, None)["expected"]
    header, *rows = expected["grades.csv"].splitlines()
    numbers = {"ExampleHeader": f"\\texttt{{{header}}}", "ExampleRows": len(rows)}
    return numbers | {f"ExampleRow{'ABCDEFGH'[i]}": f"\\texttt{{{row}}}" for i, row in enumerate(rows[:EXAMPLE_ROWS])}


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


def current_runs() -> list[dict]:
    """The result.json of the one run in outputs/ of each use case by HARNESS on sweep.yaml's model, of its task's current
    code and the benchmark's current version, with its run folder under "folder"."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in tasks()}
    results = []
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text())
        given = result["run"]
        if (given["harness"], given["model"], given["benchmark_version"]) == (HARNESS, model_name(), version) and hashes.get(given["task"]) == given["task_code_hash"]:
            results.append(result | {"folder": path.parent})
    cases = {(case.plugin, case.id) for task in tasks() for case in plugins.use_cases(task)}
    made = [(r["run"]["task"], r["run"]["case"]) for r in results]
    if len(made) != len(set(made)):
        raise ValueError("outputs/ holds more than one current run of a use case")
    if missing := cases - set(made):
        raise ValueError(f"the sweep is not finished: {len(missing)} of {len(cases)} use cases have no current {HARNESS} run in outputs/")
    return results


def right(result: dict) -> bool:
    """Whether the verifier judged the run right; a run that ended in an error before the verifier ran is wrong."""
    return result["result"]["check"] is not None and result["result"]["check"]["correct"]


def accuracy(results: list[dict]) -> str:
    return f"{100 * mean(right(r) for r in results):.1f}"


def levels(results: list[dict]) -> dict[str, str]:
    """Each task's level, by the mean tool calls of its runs."""
    calls: dict[str, list[int]] = {}
    for r in results:
        calls.setdefault(r["run"]["task"], []).append(r["efficiency"]["tool_calls"])
    return {task: next(name for name, bound in LEVELS if bound is None or mean(made) <= bound) for task, made in calls.items()}


def per_level(results: list[dict], level: dict[str, str]) -> dict[str, list[str]]:
    """Each level's HARNESS mean model seconds, cost in US cents and accuracy per run on its tasks; a level that holds no
    task has no runs to average, and its cells are a dash."""
    cells = {}
    for name, _ in LEVELS:
        runs = [r for r in results if level[r["run"]["task"]] == name]
        cells[name] = [f"{mean(r['efficiency']['seconds']['model'] for r in runs):.1f}", f"{100 * mean(r['efficiency']['cost_usd'] for r in runs):.2f}",
                       accuracy(runs)] if runs else ["--"] * 3
    return cells


def difficulty(results: list[dict], level: dict[str, str]) -> str:
    """One row per level: its tasks, the range of their mean tool calls and per_level's cells."""
    lines = ["\\begin{tabular*}{\\columnwidth}{@{\\extracolsep{\\fill}}lrlrrr@{}}", "\\toprule",
             "Level & Tasks & Tool calls & Model (s) & Cost (\\textcent) & Right (\\%) \\\\", "\\midrule"]
    cells = per_level(results, level)
    low = None
    for name, bound in LEVELS:
        span = f"Up to {bound}" if low is None else f"Over {low}" if bound is None else f"{low}--{bound}"
        lines.append(f"{name} & {list(level.values()).count(name)} & {span} & {' & '.join(cells[name])} \\\\")
        low = bound
    return "\n".join([*lines, "\\midrule", f"All & {len(level)} & & & & {accuracy(results)} \\\\", "\\bottomrule", "\\end{tabular*}"]) + "\n"


def hardness(results: list[dict], level: dict[str, str]) -> str:
    """One row per category, most tasks first: its tasks at each level and HARNESS's accuracy on its use cases."""
    category = category_of()
    rows = []
    for name, n in ranked(category.values()):
        held = [task for task in level if category[task] == name]
        rows.append([name, str(n), *(str([level[task] for task in held].count(lvl)) for lvl, _ in LEVELS),
                     accuracy([r for r in results if category[r["run"]["task"]] == name])])
    head = ["Category & Tasks & " + " & ".join(name for name, _ in LEVELS) + " & Accuracy (\\%) \\\\"]
    return tabular("@{}lrrrrr@{}", head, rows)


def run_numbers(results: list[dict], level: dict[str, str]) -> dict[str, object]:
    """The runs' counts and accuracy, and the metrics of the running example's run: its seconds, calls and cost in US cents."""
    [spent] = [r["efficiency"] for r in results if (r["run"]["task"], r["run"]["case"]) == (EXAMPLE["task"], EXAMPLE["case"])]
    return {
        "NumRuns": thousands(len(results)),
        "NumErrors": len([r for r in results if r["result"]["check"] is None]),
        "Accuracy": accuracy(results),
        **{f"Num{name}Tasks": list(level.values()).count(name) for name, _ in LEVELS},
        **{f"{name}{key}": value for name, cells in per_level(results, level).items() for key, value in zip(("ModelTime", "Cost", "Accuracy"), cells)},
        # What the tasks at a level hold: a live service, starting files, dates that move with the run.
        "NumHardLiveTasks": len([task for task in level if level[task] == "Hard" and any(case.hosts for case in plugins.use_cases(task))]),
        "NumEasyNoFileTasks": len([task for task in level if level[task] == "Easy" and not any(case.files for case in plugins.use_cases(task))]),
        "NumMediumRelativeTasks": len([task for task in level if level[task] == "Medium" and any(case.relative for case in plugins.use_cases(task))]),
        "ExampleTotal": f"{spent['seconds']['total']:.1f}",
        "ExampleModel": f"{spent['seconds']['model']:.1f}",
        "ExampleTool": f"{spent['seconds']['tools']:.1f}",
        "ExampleModelCalls": spent["model_calls"],
        "ExampleToolCalls": spent["tool_calls"],
        "ExampleCost": f"{100 * spent['cost_usd']:.2f}",
    }


HEADER = "% Generated by make_tables.py from the repo; do not edit.\n"


def write(numbers: dict[str, object]) -> None:
    (TABLES / "numbers.tex").write_text(HEADER + "".join(number(name, value) for name, value in numbers.items()))


def main() -> None:
    TABLES.mkdir(exist_ok=True)
    categories_table, categories_numbers = categories()
    drops_table, drops_numbers = drops()
    numbers = counts() | settings() | categories_numbers | drops_numbers | example_rows()
    write(numbers)
    (TABLES / "model.tex").write_text(HEADER + model())
    (TABLES / "entry_types.tex").write_text(HEADER + entry_types())
    (TABLES / "categories.tex").write_text(HEADER + categories_table)
    (TABLES / "drops.tex").write_text(HEADER + drops_table)
    for name, value in numbers.items():
        print(f"{name} = {value}")
    results = current_runs()
    level = levels(results)
    runs = run_numbers(results, level)
    write(numbers | runs)
    (TABLES / "difficulty.tex").write_text(HEADER + difficulty(results, level))
    (TABLES / "hardness.tex").write_text(HEADER + hardness(results, level))
    for name, value in runs.items():
        print(f"{name} = {value}")


if __name__ == "__main__":
    main()
