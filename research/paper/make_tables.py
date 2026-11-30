"""The paper's numbers and tables, from the repo: research/paper/tables/*.tex.

    uv run research/paper/make_tables.py

numbers.tex: every count the text states, as macros, from tasks/, benchmark/ and pyproject.toml.
dataset.tex: the tasks by what make_cases.py made of them. results.tex: one row per harness and model
from outputs/summary.json, or a placeholder saying the full sweep is pending when there is none.
prompt.txt: the prompt every harness gets, from benchmark/config.yaml.
"""

import collections
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TABLES = Path(__file__).resolve().parent / "tables"
# make_cases.py's bug for a task whose verifier rejects the reference's own answer without the plugin's tools.
NEEDS_TOOLS = "needs the plugin's tools"


def field(mapping: dict, name: str):
    """A slimconfig YAML entry by name: its key may carry a type, as in `tasks > dict[...]`."""
    [value] = [value for key, value in mapping.items() if key.split(" > ")[0] == name]
    return value


def number(name: str, value) -> str:
    return f"\\newcommand{{\\{name}}}{{{value}}}\n"


def counts() -> dict[str, object]:
    tasks = sorted(path for path in (ROOT / "tasks").iterdir() if path.is_dir())
    sources = json.loads((ROOT / "tasks/sources.json").read_text())
    if sorted(sources) != [path.name for path in tasks]:
        raise ValueError("tasks/sources.json does not name exactly the folders in tasks/")
    made = [json.loads((path / "cases.json").read_text()) for path in tasks if (path / "cases.json").is_file()]
    kept = [cases for cases in made if cases["bug"] is None]
    bugs = [cases["bug"] for cases in made if cases["bug"] is not None]
    kinds = collections.Counter()
    network = 0
    for cases in kept:
        manifest = yaml.safe_load((ROOT / "tasks" / cases["plugin"] / "nanoagent.yaml").read_text())
        task = field(manifest, "tasks")[cases["task"]]
        kinds[task["runner"] + ("" if task.get("reference") or task["runner"] == "tool" else "-unpinned")] += 1
        network += bool(field(field(manifest, "permissions"), "network")["hosts"])
    needs_tools = sum(bug.startswith(NEEDS_TOOLS) for bug in bugs)
    not_readied = sum("could not be readied" in bug for bug in bugs)
    return {
        "NumTasks": len(tasks),
        "NumAccounts": len({source["repo"].split("/")[3].lower() for source in sources.values()}),
        "NumMade": len(made),
        "NumNotMade": len(tasks) - len(made),
        "NumKept": len(kept),
        "NumBugs": len(bugs),
        "NumBugNeedsTools": needs_tools,
        "NumBugNotReadied": not_readied,
        "NumBugNoCase": len(bugs) - needs_tools - not_readied,
        "NumAnswerCases": sum(len(cases["answer"]) for cases in kept),
        "NumRefuseCases": sum(len(cases["refuse"]) for cases in kept),
        "NumAgentPinned": kinds["agent"],
        "NumAgentUnpinned": kinds["agent-unpinned"],
        "NumDecide": kinds["decide"],
        "NumTool": kinds["tool"],
        "NumNetwork": network,
    }


def settings() -> dict[str, object]:
    run = yaml.safe_load((ROOT / "benchmark/config.yaml").read_text())
    sweep = yaml.safe_load((ROOT / "benchmark/sweep.yaml").read_text())
    make = yaml.safe_load((ROOT / "benchmark/make_cases.yaml").read_text())
    [model] = sweep["models"]
    prices = field(run, "prices")[model]
    options = field(run, "harness_options")
    pyproject = (ROOT / "pyproject.toml").read_text()
    pi = json.loads((ROOT / "benchmark/pi-runner/package.json").read_text())["devDependencies"]
    verifier_timeout = re.search(r"^VERIFIER_TIMEOUT = ([\d.]+)$", (ROOT / "benchmark/plugins.py").read_text(), re.M).group(1)
    return {
        "Model": model.replace("_", r"\_"),
        "Harnesses": len(sweep["harnesses"]),
        "MaxParallel": sweep["max_parallel"],
        "Timeout": f"{run['timeout']:g}",
        "SyncTimeout": f"{run['sync_timeout']:g}",
        "VerifierTimeout": f"{float(verifier_timeout):g}",
        "PriceInput": f"{prices['input']:g}",
        "PriceCached": f"{prices['cached_input']:g}",
        "PriceCacheWrite": f"{prices['cache_write']:g}",
        "PriceOutput": f"{prices['output']:g}",
        "CodexVersion": options["codex"]["package"].rsplit("@", 1)[1],
        "DshVersion": options["dsh"]["package"].rsplit("@", 1)[1],
        "PiThinking": options["pi"]["thinking_level"],
        "DshThinking": options["dsh"]["thinking_level"],
        "HermesVersion": re.search(r'"hermes-agent==([^"]+)"', pyproject).group(1),
        "PiVersion": pi["@earendil-works/pi-coding-agent"],
        "CaseAttempts": make["attempts"],
        "CaseFileChars": f"{make['file_chars']:,}".replace(",", "{,}"),
        "CaseSourceChars": f"{make['source_chars']:,}".replace(",", "{,}"),
    }


def dataset(numbers: dict[str, object]) -> str:
    rows = [
        ("Tasks collected", "NumTasks"),
        (r"\quad cases file not yet made", "NumNotMade"),
        (r"\quad entered as having a bug", "NumBugs"),
        (r"\qquad verifier needs the plugin's tools", "NumBugNeedsTools"),
        (r"\qquad no proposed case was kept", "NumBugNoCase"),
        (r"\qquad plugin could not be readied", "NumBugNotReadied"),
        (r"\quad benchmarked (has cases)", "NumKept"),
        (r"\qquad agent task, pinned by a reference tool", "NumAgentPinned"),
        (r"\qquad agent task, judged by its verifier alone", "NumAgentUnpinned"),
        (r"\qquad decide task, pinned", "NumDecide"),
        (r"\qquad tool task, pinned by its one tool", "NumTool"),
        ("Cases to answer", "NumAnswerCases"),
        ("Cases to refuse", "NumRefuseCases"),
    ]
    body = "".join(f"{label} & {numbers[name]} \\\\\n" for label, name in rows)
    return (
        "\\begin{table}[t]\n\\caption{The tasks, by what case construction made of them (generated from \\texttt{tasks/}).}\n"
        "\\label{tab:dataset}\n\\vskip 0.1in\n\\begin{center}\\begin{small}\n\\begin{tabular}{lr}\n\\toprule\n"
        f"{body}\\bottomrule\n\\end{{tabular}}\n\\end{{small}}\\end{{center}}\n\\vskip -0.1in\n\\end{{table}}\n"
    )


def results() -> str:
    path = ROOT / "outputs/summary.json"
    head = (
        "\\begin{table*}[t]\n\\caption{Every harness on the model, summed over its runs (generated from \\texttt{outputs/summary.json}).}\n"
        "\\label{tab:results}\n\\vskip 0.1in\n\\begin{center}\\begin{small}\n\\begin{tabular}{llrrrrrrr}\n\\toprule\n"
        "Harness & Model & Runs & Correct & Errors & Avg.\\ latency (s) & Model time (s) & Tokens in / out & Cost (USD) \\\\\n\\midrule\n"
    )
    if path.is_file():
        rows = json.loads(path.read_text())
        body = "".join(
            f"\\texttt{{{row['harness']}}} & \\texttt{{{row['model']}}} & {row['runs']} & {row['correct']} & {row['errors']} & {row['avg_latency_seconds']:.1f}"
            f" & {row['model_seconds']:.1f} & {row['input_tokens']:,} / {row['output_tokens']:,} & {row['cost']:.4f} \\\\\n"
            for row in rows
        )
    else:
        body = "\\multicolumn{9}{c}{\\textit{Pending full sweep: no \\texttt{outputs/summary.json} yet.}} \\\\\n"
    return head + body + "\\bottomrule\n\\end{tabular}\n\\end{small}\\end{center}\n\\vskip -0.1in\n\\end{table*}\n"


def prompt() -> str:
    """The prompt every harness gets (config.yaml's), each placeholder shown as <name>."""
    template = yaml.safe_load((ROOT / "benchmark/config.yaml").read_text())["prompt"]
    return re.sub(r"(?<!\{)\{(\w+)\}(?!\})", r"<\1>", template).replace("{{", "{").replace("}}", "}") + "\n"


def main() -> None:
    TABLES.mkdir(exist_ok=True)
    numbers = counts() | settings()
    (TABLES / "numbers.tex").write_text("% Generated by make_tables.py from the repo; do not edit.\n" + "".join(number(name, value) for name, value in numbers.items()))
    (TABLES / "dataset.tex").write_text(dataset(numbers))
    (TABLES / "results.tex").write_text(results())
    (TABLES / "prompt.txt").write_text(prompt())
    for name, value in numbers.items():
        print(f"{name} = {value}")


if __name__ == "__main__":
    main()
