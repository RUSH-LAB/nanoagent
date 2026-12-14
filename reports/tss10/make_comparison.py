"""The report's main comparison: NanoAgent with its handbook flag off (the whole policy.txt in its prompt) against flag on
(policy.txt compressed with Bloom filters), with two controls and Codex as the reference, from the current runs in outputs/.

    uv run --with matplotlib reports/tss10/make_comparison.py

It reads report.yaml (the tasks) and comparison.yaml beside it (overrides as key=value after the script; outputs=<folder>
reads another outputs folder) and writes, beside it, comparison.tex (a \\Cmp... macro for every number the report cites,
and its tables as the macros \\CmpArmTable, \\CmpTaskTable, \\CmpLengthTable (the tasks by handbook length), \\CmpFormalTable and, per task and harness, \\CmpByTaskRightTable,
\\CmpByTaskInputTable, \\CmpByTaskBilledTable and \\CmpByTaskSecondsTable), comparison.json (the same numbers) and
comparison_plot.pdf and comparison_length_plot.pdf (the results against handbook length). Every mode compresses a
handbook of any length; large_words only groups the tasks into long and short handbooks (the Large and Small macros).
The statistics are the ones PREREGISTRATION.md declares. A second model is compared with, say,
model=openai/gpt-oss-120b prefix=Gpt: the macros are then \\Gpt... and the files comparison_gpt.tex, .json and _plot.pdf.

A run counts when it is of the model compared, its task's current code and the benchmark's current version, as in
make_numbers.py. A NanoAgent arm's runs are of the installed harness version, or of an older one only where the run sent
the very handbook text the installed version sends: its raw/<harness>/handbook.json gives the same mode, "sent" and
SHA-256 as formal/index.json (written by make_formal.py from the installed build, whose commit it must name). The
NanoAgent builds differ only in nanoagent.handbook.compress, so such a run had the same system prompt. Any other run of
an older version fails the script, naming it, so runs of a build that sent other text are never pooled; a harness that
is not NanoAgent must have runs of one version only. The two main arms need a run of every case, and as many runs of each case as
each other; a control or the reference is left out when it has no run and otherwise needs a run of every case. A run
that ended in an error is a failure (make_numbers.right), and each arm's errors are counted. Every run of a NanoAgent arm
records its handbook in raw/<harness>/handbook.json, which must name the task's policy.txt, and all the runs of a task
in an arm must have sent the same bytes. offline/gate.json (see make_offline.py) says which cases a control's text
lacks a deciding line of.
"""

import json
import math
import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import yaml
from omegaconf import MISSING
from slimconfig import load_config

from make_numbers import ROOT, ReportConfig, macro, plugins, right, short, stats, tex

HERE = Path(__file__).resolve().parent
Case = tuple[str, str]
Arm = dict[Case, list[dict]]


@dataclass
class ComparisonConfig(ReportConfig):
    """report.yaml's fields and comparison.yaml's, each explained there."""

    model: str = MISSING
    flag_off: str = MISSING
    flag_on: str = MISSING
    controls: list[str] = MISSING
    reference: str = MISSING
    more_references: list[str] = MISSING
    first_repeats: int = MISSING
    prefix: str = MISSING
    outputs: str = MISSING
    large_words: int = MISSING
    margin: float = MISSING
    resamples: int = MISSING
    seed: int = MISSING


def installed() -> tuple[str, dict]:
    """The installed NanoAgent build's harness version, and formal/index.json, which must be of that build."""
    sys.path.insert(0, str(ROOT / "benchmark"))
    import run as benchmark_run  # noqa: PLC0415

    version = benchmark_run.harness_version("nanoagent")
    index = json.loads((HERE / "formal" / "index.json").read_text(encoding="utf-8"))
    if not version.endswith("+" + index["nanoagent_commit"][:8]):
        raise SystemExit(f"formal/index.json is of nanoagent {index['nanoagent_commit'][:8]}, not the installed {version}: run make_formal.py first")
    return version, index


def equivalent(result: dict, folder: Path, index: dict) -> bool:
    """Whether a NanoAgent run sent the handbook text the installed build sends for its task."""
    run = result["run"]
    record = json.loads((folder / "raw" / run["harness"] / "handbook.json").read_text(encoding="utf-8"))
    now = index["tasks"][run["task"]]["handbook"][record["mode"]]
    return (record["sent"], record["sha256"]) == (now["sent"], now["sha256"])


def current(config: ComparisonConfig) -> tuple[dict[str, Arm], dict[str, str]]:
    """Each harness's current runs of each case, oldest first (only the first ``config.first_repeats`` of them when
    that is not 0), each result given its run folder as "folder"; and each harness's version. A NanoAgent run of an
    older version counts only when it sent the text the installed build sends, and fails the script otherwise."""
    folder = ROOT / config.outputs
    if not folder.is_dir():
        raise SystemExit(f"{folder} is not a folder")
    version = plugins.benchmark_version()
    nanoagent_version, index = installed()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    arms: dict[str, Arm] = {name: {} for name in (config.flag_off, config.flag_on, *config.controls, *references(config))}
    versions: dict[str, dict[str, int]] = {name: {} for name in arms}
    for path in sorted(folder.glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if run["harness"] in arms and run["model"] == config.model and run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            if run["harness"].startswith("nanoagent") and run["harness_version"] != nanoagent_version and not equivalent(result, path.parent, index):
                raise SystemExit(f"{path.parent.name} is of {run['harness_version']} and sent other text than {nanoagent_version}: move it out of {folder}")
            result["folder"] = path.parent
            arms[run["harness"]].setdefault((run["task"], run["case"]), []).append(result)
            versions[run["harness"]][run["harness_version"]] = versions[run["harness"]].get(run["harness_version"], 0) + 1
    for name, seen in versions.items():
        if len(seen) > 1 and not name.startswith("nanoagent"):
            listed = ", ".join(f"{v} ({n} runs)" for v, n in sorted(seen.items()))
            raise SystemExit(f"{name} has current runs of {len(seen)} harness versions, {listed}: move the stale ones out of {folder} first")
    for made in arms.values():
        for runs in made.values():
            runs.sort(key=lambda r: r["run"]["started_at"])
            if config.first_repeats:
                del runs[config.first_repeats:]
    shown = {name: (nanoagent_version if name.startswith("nanoagent") else next(iter(seen))) for name, seen in versions.items() if seen}
    return arms, shown


def references(config: ComparisonConfig) -> list[str]:
    """The reference harnesses: the one the figure draws, then the others."""
    return [config.reference, *config.more_references]


def complete(config: ComparisonConfig, arms: dict[str, Arm], cases: list[Case]) -> dict[str, Arm]:
    """The arms found, each holding only the task cases, failing when a main arm lacks a case, the two main arms differ
    in a case's runs, or a control or the reference has some cases but not all."""
    found = {}
    for name, made in arms.items():
        if not made and name not in (config.flag_off, config.flag_on):
            print(f"{name}: no current runs, left out")
            continue
        if missing := [c for c in cases if c not in made]:
            raise SystemExit(f"{name} has no current run of {missing[0][0]} case {missing[0][1]} ({len(missing)} of {len(cases)} cases have none): run it with ./run.sh sweep first")
        found[name] = {c: made[c] for c in cases}
    for c in cases:
        if len(found[config.flag_off][c]) != len(found[config.flag_on][c]):
            raise SystemExit(f"{c[0]} case {c[1]} has {len(found[config.flag_off][c])} runs on {config.flag_off} but {len(found[config.flag_on][c])} on {config.flag_on}: the main arms need as many of each case")
    return found


def repeats(made: Arm) -> list[int]:
    """The cases with a first run, a second, and so on."""
    return [sum(len(runs) > k for runs in made.values()) for k in range(max(map(len, made.values())))]


def formalization(config: ComparisonConfig, arms: dict[str, Arm]) -> dict[str, dict[str, dict]]:
    """Each NanoAgent arm's handbook per task, from its runs' raw/<harness>/handbook.json: mode, how the text came about
    (sent), words in and sent, omission markers, the sha256 of the text and the mean milliseconds. Fails unless every run
    found a handbook (file, null when the skill has none), every run of a task in an arm sent the same bytes, every run
    of an arm used one mode, and every arm read the same words of a task's handbook."""
    formal: dict[str, dict[str, dict]] = {}
    for name in [name for name in arms if name not in references(config)]:
        formal[name] = {}
        for task in config.tasks:
            books = []
            for runs in [runs for (t, _), runs in arms[name].items() if t == task]:
                for r in runs:
                    if not (file := r["folder"] / "raw" / name / "handbook.json").is_file():
                        raise SystemExit(f"{file} is missing: every {name} run records the handbook it sent")
                    books.append(json.loads(file.read_text(encoding="utf-8")))
                    if books[-1]["file"] is None:
                        raise SystemExit(f"{file} says the skill has no handbook: every task compared needs its policy.txt")
            if len(shas := {b["sha256"] for b in books}) != 1:
                raise SystemExit(f"{name}'s runs of {task} sent {len(shas)} different handbooks ({', '.join(sorted(s[:12] for s in shas))}): the text must be byte-identical for every case")
            book = books[0]
            formal[name][task] = {key: book[key] for key in ("mode", "sent", "words_in", "words_sent", "markers", "sha256")} | {"milliseconds": mean(b["milliseconds"] for b in books)}
        if len(modes := {formal[name][task]["mode"] for task in config.tasks}) != 1:
            raise SystemExit(f"{name}'s runs used the handbook modes {', '.join(sorted(modes))}: an arm runs one mode")
    for task in config.tasks:
        if len(words := {formal[name][task]["words_in"] for name in formal}) != 1:
            raise SystemExit(f"the arms read {task}'s handbook as {', '.join(map(str, sorted(words)))} words: they must read the same policy.txt")
    return formal


def prompt(runs: list[dict]) -> float:
    """The mean prompt tokens of the runs' first model call, as the provider counted them (the last usage of
    raw/model/001.response): the system prompt with the handbook, the tool definitions and the request, before any
    tool output. A run that ended in an error may have none and is left out; any other run without one fails."""
    counts = []
    for r in runs:
        file = r["folder"] / "raw" / "model" / "001.response"
        found = re.findall(r'"prompt_tokens":(\d+)', file.read_text(encoding="utf-8")) if file.is_file() else []
        if found:
            counts.append(int(found[-1]))
        elif r["result"]["error"] is None:
            raise SystemExit(f"{file} has no usage: every run without an error records its first call's prompt tokens")
    return mean(counts)


def rate(runs: list[dict]) -> float:
    return sum(map(right, runs)) / len(runs)


def cold(result: dict, prices: dict) -> float:
    """The run's dollars at list prices with nothing cached: every input token at the input price, output at the output price."""
    tokens = result["efficiency"]["tokens"]
    return (tokens["input"] * prices["input"] + tokens["output"] * prices["output"]) / 1e6


def reads_policy(result: dict) -> bool:
    """Whether a tool call of the run's transcript mentions policy.txt."""
    transcript = json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))
    return any(e["type"] == "assistant_tool_call" and "policy.txt" in json.dumps(e["content"]) for e in transcript["entries"])


def interval(values: dict[str, list[float]], statistic, config: ComparisonConfig) -> tuple[float, float]:
    """The 95% percentile interval of ``statistic`` over the bootstrap: each task's case values resampled with
    replacement within the task (stratified), ``config.resamples`` times from ``config.seed``."""
    draw = random.Random(config.seed)
    n = config.resamples
    estimates = sorted(statistic([v for vs in values.values() for v in draw.choices(vs, k=len(vs))]) for _ in range(n))
    return estimates[round(0.025 * (n - 1))], estimates[round(0.975 * (n - 1))]


def sign_test(differences: list[float]) -> tuple[int, int, float]:
    """Cases better on, worse on, and the exact two-sided sign test's p-value over the nonzero differences."""
    up, down = sum(d > 0 for d in differences), sum(d < 0 for d in differences)
    n = up + down
    return up, down, min(1.0, 2 * sum(math.comb(n, k) for k in range(min(up, down) + 1)) / 2**n) if n else 1.0


def flat(values: dict[str, list[float]]) -> list[float]:
    return [v for vs in values.values() for v in vs]


def change(values: list[float]) -> float:
    """The geometric mean of log ratios as a percent change."""
    return 100 * (math.exp(mean(values)) - 1)


def tokens(runs: list[dict]) -> list[int]:
    """The input tokens of the runs that made a model call. A run that ended in a provider error before any call (a
    failure for accuracy) has none, so the token comparisons leave it out, and a case with no such run on an arm too."""
    return [r["efficiency"]["tokens"]["input"] for r in runs if r["efficiency"]["tokens"]["input"] > 0]


def compare(config: ComparisonConfig, arms: dict[str, Arm], scopes: dict[str, list[str]], prices: dict) -> dict[str, float | int | str]:
    """Flag on against flag off over each scope of tasks: the accuracy difference in points (mean of the per-case
    differences, its interval, the sign test and the margin), the input tokens' paired geometric-mean ratio as a percent
    change with its interval, the change in the first model call's prompt tokens, and the change in mean billed, billed repeat-1 and cold-equivalent dollars per run."""
    off, on = arms[config.flag_off], arms[config.flag_on]
    out: dict[str, float | int | str] = {}
    for scope, tasks in scopes.items():
        cases = [c for c in off if c[0] in tasks]
        by_task = {task: [c for c in cases if c[0] == task] for task in tasks}
        d = {task: [100 * (rate(on[c]) - rate(off[c])) for c in made] for task, made in by_task.items()}
        logs = {task: [math.log(mean(tokens(on[c])) / mean(tokens(off[c]))) for c in made if tokens(on[c]) and tokens(off[c])] for task, made in by_task.items()}
        up, down, p = sign_test(flat(d))
        low, high = interval(d, mean, config)
        out |= {f"{scope}Cases": len(cases), f"{scope}OffAccuracy": 100 * rate([r for c in cases for r in off[c]]), f"{scope}OnAccuracy": 100 * rate([r for c in cases for r in on[c]]),
                f"{scope}Diff": mean(flat(d)), f"{scope}DiffLow": low, f"{scope}DiffHigh": high, f"{scope}SignBetter": up, f"{scope}SignWorse": down, f"{scope}SignP": p}
        low, high = interval(logs, change, config)
        out |= {f"{scope}InputChange": change(flat(logs)), f"{scope}InputChangeLow": low, f"{scope}InputChangeHigh": high}
        for key, dollars in {"Billed": lambda arm: mean(r["efficiency"]["cost_usd"] for c in cases for r in arm[c]),
                             "BilledFirst": lambda arm: mean(arm[c][0]["efficiency"]["cost_usd"] for c in cases),
                             "Cold": lambda arm: mean(cold(r, prices) for c in cases for r in arm[c]),
                             "Seconds": lambda arm: mean(r["efficiency"]["seconds"]["total"] for c in cases for r in arm[c]),
                             "Output": lambda arm: mean(r["efficiency"]["tokens"]["output"] for c in cases for r in arm[c]),
                             "ModelCalls": lambda arm: mean(r["efficiency"]["model_calls"] for c in cases for r in arm[c]),
                             "Prompt": lambda arm: prompt([r for c in cases for r in arm[c]])}.items():
            out[f"{scope}{key}Change"] = 100 * (dollars(on) / dollars(off) - 1)
    low = out["AllDiffLow"]
    if low > config.margin:
        verdict = f"the loss is smaller than {-config.margin:g} points (the interval's lower end is above {config.margin:g})"
    elif out["AllDiffHigh"] < 0:
        verdict = f"a loss is detected, and one above {-config.margin:g} points is not ruled out"
    else:
        verdict = f"no loss detected; a loss above {-config.margin:g} points is not ruled out"
    return out | {"MarginMet": "yes" if low > config.margin else "no", "Verdict": verdict}


def versus(config: ComparisonConfig, numbers: dict, arms: dict[str, Arm]) -> dict[str, float]:
    """Each main arm against each reference harness found, over all tasks: the percent change of its mean input tokens,
    billed and cold-equivalent dollars and seconds per run from the reference's (a ratio of means, not paired), and its
    accuracy minus the reference's in points."""
    out = {}
    for name in (config.flag_off, config.flag_on):
        for other in [r for r in references(config) if r in arms]:
            pair = f"{macro(name)}Vs{macro(other)}"
            out |= {f"{pair}{key}Change": 100 * (numbers[f"{macro(name)}{key}"] / numbers[f"{macro(other)}{key}"] - 1) for key in ("Input", "Billed", "Cold", "Seconds")}
            out[f"{pair}Points"] = numbers[f"{macro(name)}Accuracy"] - numbers[f"{macro(other)}Accuracy"]
    return out


def by_task(config: ComparisonConfig, arms: dict[str, Arm]) -> dict[str, float | int]:
    """Each arm's runs, runs right, mean input tokens, billed dollars, seconds and model calls per run on each task; and, for
    a NanoAgent arm, the prompt tokens of the first model call."""
    out: dict[str, float | int] = {}
    for name, made in arms.items():
        for task in config.tasks:
            runs = [r for (t, _), rs in made.items() if t == task for r in rs]
            s = stats(runs)
            out |= {f"{macro(task, name)}Runs": s["runs"], f"{macro(task, name)}Right": s["right"], f"{macro(task, name)}Input": s["input"],
                    f"{macro(task, name)}Billed": s["cost"] / s["runs"], f"{macro(task, name)}Seconds": s["seconds"],
                    f"{macro(task, name)}ModelCalls": float(mean(r["efficiency"]["model_calls"] for r in runs))}
            if name not in references(config):
                out[f"{macro(task, name)}Prompt"] = prompt(runs)
    return out


def gate_split(arms: dict[str, Arm], formal: dict[str, dict[str, dict]]) -> dict[str, int]:
    """For each control mode the offline gate judged (offline/gate.json, e.g. air): every NanoAgent arm's runs right
    and runs on the cases where that mode's text lacks a line the answer depends on (missed) and on the others (kept)."""
    out: dict[str, int] = {}
    modes = {next(iter(books.values()))["mode"] for books in formal.values()}
    for gate in json.loads((HERE / "offline" / "gate.json").read_text(encoding="utf-8")):
        if gate["mode"] not in modes or gate["cases_kept"] in (0, gate["cases"]):
            continue
        missed = {(task, case) for task, found in gate["tasks"].items() for case in found["missed"]}
        for name in formal:
            for key, cases in {"Missed": [c for c in arms[name] if c in missed], "Kept": [c for c in arms[name] if c not in missed]}.items():
                runs = [r for c in cases for r in arms[name][c]]
                out |= {f"{macro(name)}Gate{macro(gate['mode'])}{key}Right": sum(map(right, runs)), f"{macro(name)}Gate{macro(gate['mode'])}{key}Runs": len(runs),
                        f"Gate{macro(gate['mode'])}{key}Cases": len(cases)}
    return out


def per_arm(config: ComparisonConfig, made: Arm, large: list[str], small: list[str], prices: dict) -> dict[str, float | int | str]:
    """An arm's runs, runs right and accuracy (with its interval, over all tasks, the long ones and the short ones), errors, the
    guards (mean output and reasoning tokens, model and tool calls, seconds; runs with a tool call naming policy.txt), its
    mean input tokens, its dollars: billed per run, in all and on repeat 1, cold-equivalent per run, billed per right, the runs
    right on each repeat, the cases whose repeats disagree (flips), and the accuracy over the runs that did not end in an error."""
    runs = [r for rs in made.values() for r in rs]
    s = stats(runs)
    out: dict[str, float | int | str] = {
        "Runs": s["runs"], "Right": s["right"], "Errors": sum(r["result"]["error"] is not None for r in runs), "Accuracy": 100 * s["right"] / s["runs"],
        "Input": s["input"], "CachedShare": 100 * s["cached"] / s["input"], 
        "OutputDollarShare": 100 * s["output"] * prices["output"] / 1e6 / (s["cost"] / s["runs"]), "Output": s["output"], "Reasoning": mean(r["efficiency"]["tokens"]["reasoning"] for r in runs),
        "ModelCalls": mean(r["efficiency"]["model_calls"] for r in runs), "ToolCalls": mean(r["efficiency"]["tool_calls"] for r in runs), "Seconds": s["seconds"],
        "Billed": s["cost"] / s["runs"], "BilledTotal": s["cost"], "BilledFirst": mean(rs[0]["efficiency"]["cost_usd"] for rs in made.values()),
        "Cold": mean(cold(r, prices) for r in runs), "PerRight": s["cost"] / s["right"] if s["right"] else "n/a", "PolicyReads": sum(map(reads_policy, runs)),
    }
    for k in range(max(map(len, made.values()))):
        out[f"Right{macro(f'repeat {k + 1}')}"] = sum(right(rs[k]) for rs in made.values() if len(rs) > k)
    out["Flips"] = sum(len({right(r) for r in rs}) > 1 for rs in made.values())
    finished = [r for r in runs if r["result"]["error"] is None]
    out["AccuracyFinished"] = 100 * sum(map(right, finished)) / len(finished)
    for scope, tasks in {"": config.tasks, "Large": large, "Small": small}.items():
        rates = {task: [100 * rate(rs) for (t, _), rs in made.items() if t == task] for task in tasks}
        low, high = interval(rates, mean, config)
        out |= {f"{scope}AccuracyCase": mean(flat(rates)), f"{scope}AccuracyLow": low, f"{scope}AccuracyHigh": high}
    return out


def text(name: str, value: float | int | str) -> str:
    """A number as the report prints it: dollars to 4 places (totals to 2), tokens whole, p-values to 3 digits, the rest to 1 place."""
    if isinstance(value, str):
        return tex(value)
    if isinstance(value, int):
        return f"{value:,}"
    if name.endswith("SignP"):
        return f"{value:.3g}"
    if "Change" in name:
        return f"{value:.1f}"
    if name.endswith("Total"):
        return f"{value:.2f}"
    if any(key in name for key in ("Billed", "Cold", "PerRight")):
        return f"{value:.4f}"
    if name.endswith(("Input", "Output", "Reasoning", "Prompt")):
        return f"{value:,.0f}"
    return f"{value:.1f}"


def tables(config: ComparisonConfig, arms: dict[str, Arm], numbers: dict, formal: dict[str, dict[str, dict]]) -> tuple[list[str], list[dict]]:
    """The tables as macros, each scaled to the text width (graphicx): \\CmpArmTable (a row per arm), \\CmpTaskTable (off and on per task) and \\CmpFormalTable (the
    handbook each NanoAgent arm sent per task); and the task table's rows, for comparison.json."""
    rows = []
    for name in arms:
        n = {key: text(f"{macro(name)}{key}", numbers[f"{macro(name)}{key}"]) for key in ("Right", "Runs", "Errors", "Input", "Output", "Reasoning", "ModelCalls", "ToolCalls", "Seconds", "Billed", "Cold", "PerRight", "PolicyReads")}
        rows.append(f"{tex(name)} & {n['Right']}/{n['Runs']} & {n['Errors']} & {n['Input']} & {n['Output']} & {n['Reasoning']} & {n['ModelCalls']} & {n['ToolCalls']} & {n['Seconds']} & {n['Billed']} & {n['Cold']} & {n['PerRight']} & {n['PolicyReads']} \\\\")
    arm_table = ["\\begin{tabular}{lrrrrrrrrrrrr}\\toprule",
                 "Harness & Right & Errors & Input & Output & Reasoning & Calls & Tools & Latency (s) & \\$/run & Cold \\$/run & \\$/right & policy.txt \\\\\\midrule", *rows, "\\bottomrule\\end{tabular}"]
    off, on = arms[config.flag_off], arms[config.flag_on]
    task_rows, lines = [], []
    for task in config.tasks:
        cases = [c for c in off if c[0] == task]
        pair = [[r for c in cases for r in arm[c]] for arm in (off, on)]
        book = formal[config.flag_on][task]
        row = {"task": task, "words_in": book["words_in"], "sent_percent": 100 * book["words_sent"] / book["words_in"], "right": [sum(map(right, runs)) for runs in pair], "runs": [len(runs) for runs in pair],
               "input": [mean(r["efficiency"]["tokens"]["input"] for r in runs) for runs in pair],
               "input_change": change([math.log(mean(tokens(on[c])) / mean(tokens(off[c]))) for c in cases if tokens(on[c]) and tokens(off[c])]),
               "billed": [mean(r["efficiency"]["cost_usd"] for r in runs) for runs in pair], "prompt": [prompt(runs) for runs in pair],
               "seconds": [mean(r["efficiency"]["seconds"]["total"] for r in runs) for runs in pair],
               "points": mean(100 * (rate(on[c]) - rate(off[c])) for c in cases)}
        task_rows.append(row)
        lines.append(f"{tex(task)} & {row['words_in']:,} & {row['sent_percent']:.1f} & {row['right'][0]}/{row['runs'][0]} & {row['right'][1]}/{row['runs'][1]} & {row['prompt'][0]:,.0f} & {row['prompt'][1]:,.0f} & {row['input'][0]:,.0f} & {row['input'][1]:,.0f} & {row['input_change']:.1f} & {row['billed'][0]:.4f} & {row['billed'][1]:.4f} \\\\")
    task_table = ["\\begin{tabular}{lrrccrrrrrrr}\\toprule",
                  "Task & Words & Sent (\\%) & Right off & Right on & Prompt off & Prompt on & Input off & Input on & Change (\\%) & \\$/run off & \\$/run on \\\\\\midrule", *lines, "\\bottomrule\\end{tabular}"]
    by_length = sorted(task_rows, key=lambda row: -row["words_in"])
    length_table = ["\\begin{tabular}{lrrccrrrrr}\\toprule",
                    "Task & Words & Sent (\\%) & Right off & Right on & Points & Prompt (\\%) & Input (\\%) & \\$/run (\\%) & Seconds (\\%) \\\\\\midrule",
                    *[f"{tex(row['task'])} & {row['words_in']:,} & {row['sent_percent']:.1f} & {row['right'][0]}/{row['runs'][0]} & {row['right'][1]}/{row['runs'][1]} & {row['points']:+.1f} & "
                      f"{100 * (row['prompt'][1] / row['prompt'][0] - 1):+.1f} & {row['input_change']:+.1f} & {100 * (row['billed'][1] / row['billed'][0] - 1):+.1f} & {100 * (row['seconds'][1] / row['seconds'][0] - 1):+.1f} \\\\"
                      for row in by_length], "\\bottomrule\\end{tabular}"]
    heads = " & ".join(f"\\multicolumn{{2}}{{c}}{{{tex(name)}}}" for name in formal)
    lines = [f"{tex(task)} & {formal[config.flag_off][task]['words_in']:,} & " + " & ".join(f"{formal[name][task]['words_sent']:,} ({formal[name][task]['markers']}) & {formal[name][task]['milliseconds']:.1f}" for name in formal) + " \\\\"
             for task in config.tasks]
    formal_table = [f"\\begin{{tabular}}{{lr{'rr' * len(formal)}}}\\toprule", f" & & {heads} \\\\",
                    "Task & Words in & " + " & ".join("Sent (markers) & ms" for _ in formal) + " \\\\\\midrule", *lines, "\\bottomrule\\end{tabular}"]
    named = [("Arm", arm_table), ("Task", task_table), ("Length", length_table), ("Formal", formal_table)]
    for key in ("Right", "Input", "Billed", "Seconds"):
        rows = [f"{tex(task)} & " + " & ".join(text(f"{macro(task, name)}{key}", numbers[f"{macro(task, name)}{key}"]) + (f"/{numbers[f'{macro(task, name)}Runs']}" if key == "Right" else "") for name in arms) + " \\\\"
                for task in config.tasks]
        named.append((f"ByTask{key}", [f"\\begin{{tabular}}{{l{'r' * len(arms)}}}\\toprule", "Task & " + " & ".join(map(tex, arms)) + " \\\\\\midrule", *rows, "\\bottomrule\\end{tabular}"]))
    return [f"\\newcommand{{\\{config.prefix}{name}Table}}{{\\noindent\\resizebox{{\\linewidth}}{{!}}{{\n" + "\n".join(body) + "}}" for name, body in named], task_rows


def figure(config: ComparisonConfig, arms: dict[str, Arm], numbers: dict, formal: dict[str, dict[str, dict]], large: list[str], file: Path) -> None:
    """Left, per task and over all tasks, the runs right (the overall bars with their intervals) and the mean input
    tokens per run, flag off against on; right, the dose-response: the share of handbook words each NanoAgent arm sent
    over all tasks against its runs right, with the reference's runs right as a line."""
    fig = plt.figure(figsize=(11, 5.5))
    grid = fig.add_gridspec(2, 2, width_ratios=(2.3, 1))
    top, bottom, dose = fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[1, 0]), fig.add_subplot(grid[:, 1])
    labels = [*config.tasks, "all tasks"]
    for i, name in enumerate((config.flag_off, config.flag_on)):
        made, m = arms[name], macro(name)
        groups = [[r for (t, _), rs in made.items() if t == task for r in rs] for task in config.tasks] + [[r for rs in made.values() for r in rs]]
        xs = [x + (i - 0.5) * 0.4 for x in range(len(labels))]
        top.bar(xs, [100 * rate(g) for g in groups], 0.4, label=name)
        top.errorbar(xs[-1], numbers[f"{m}AccuracyCase"], yerr=[[numbers[f"{m}AccuracyCase"] - numbers[f"{m}AccuracyLow"]], [numbers[f"{m}AccuracyHigh"] - numbers[f"{m}AccuracyCase"]]], fmt="none", color="black", capsize=3)
        bottom.bar(xs, [mean(r["efficiency"]["tokens"]["input"] for r in g) for g in groups], 0.4)
    top.set_ylabel("Runs right (%)")
    top.set_xticks(range(len(labels)), [])
    top.set_ylim(0, 118)
    top.legend(fontsize=8, loc="upper left", ncol=2)
    top.set_title(f"{config.flag_on} - {config.flag_off}: {numbers['AllDiff']:+.1f} points, 95% CI [{numbers['AllDiffLow']:+.1f}, {numbers['AllDiffHigh']:+.1f}], {numbers['AllCases']} cases, {short(config.model)}", fontsize=9)
    bottom.set_ylabel("Input tokens per run")
    bottom.set_xticks(range(len(labels)), labels, rotation=25, ha="right", fontsize=7)
    points = sorted((numbers[f"{macro(name)}AllShare"], name) for name in formal)
    dose.plot([share for share, _ in points], [numbers[f"{macro(name)}AccuracyCase"] for _, name in points], color="grey", lw=1, zorder=1)
    for share, name in points:
        m = macro(name)
        dose.errorbar(share, numbers[f"{m}AccuracyCase"], yerr=[[numbers[f"{m}AccuracyCase"] - numbers[f"{m}AccuracyLow"]], [numbers[f"{m}AccuracyHigh"] - numbers[f"{m}AccuracyCase"]]], fmt="o", capsize=3)
        dose.annotate(name, (share, numbers[f"{m}AccuracyCase"]), textcoords="offset points", xytext=(-6, 6), ha="right", fontsize=8)
    if config.reference in arms:
        dose.axhline(numbers[f"{macro(config.reference)}AccuracyCase"], ls="--", color="grey", lw=1, label=f"{config.reference} (reads policy.txt itself)")
        dose.legend(fontsize=8, loc="lower right")
    dose.set_xlim(-5, 105)
    dose.set_xlabel(f"Handbook words sent (%), all {len(config.tasks)} tasks")
    dose.set_ylabel("Runs right (%), same tasks")
    fig.tight_layout()
    fig.savefig(file)


def length_figure(config: ComparisonConfig, task_rows: list[dict], formal: dict[str, dict[str, dict]], file: Path) -> None:
    """By handbook length (words, a point per task): the share of words each compressing arm sends; the flag-on arm's
    accuracy minus the flag-off arm's, in points; and the change in the first call's prompt tokens and in the input
    tokens per run (paired geometric mean), flag on against off."""
    fig, (sent, points, tokens) = plt.subplots(1, 3, figsize=(11, 3.4))
    rows = sorted(task_rows, key=lambda row: row["words_in"])
    words = [row["words_in"] for row in rows]
    for name, books in formal.items():
        if any(book["sent"] == "compressed" for book in books.values()):
            sent.plot(words, [100 * books[row["task"]]["words_sent"] / row["words_in"] for row in rows], "o-", ms=4, lw=1, label=name)
    sent.set_ylabel("Handbook words sent (%)")
    sent.set_ylim(0, 125)
    sent.legend(fontsize=8, loc="upper center", ncol=2)
    points.axhline(0, color="grey", lw=1)
    points.axhline(config.margin, color="grey", lw=1, ls="--")
    points.plot(words, [row["points"] for row in rows], "o", ms=5)
    points.set_ylabel("Accuracy, flag on - off (points)")
    tokens.axhline(0, color="grey", lw=1)
    tokens.plot(words, [100 * (row["prompt"][1] / row["prompt"][0] - 1) for row in rows], "s-", ms=4, lw=1, label="first-call prompt")
    tokens.plot(words, [row["input_change"] for row in rows], "o", ms=5, label="input per run")
    tokens.set_ylabel("Tokens, flag on against off (%)")
    tokens.set_ylim(top=14)
    tokens.legend(fontsize=8, loc="upper center", ncol=2)
    for axis in (sent, points, tokens):
        axis.set_xlabel("Handbook length (words)")
        axis.axvline(config.large_words, color="lightgrey", lw=1, ls=":")
    fig.suptitle(short(config.model), fontsize=9)
    fig.tight_layout()
    fig.savefig(file)


def main(config: ComparisonConfig) -> None:
    ids = {task: [case.id for case in plugins.use_cases(task)] for task in config.tasks}
    found, versions = current(config)
    arms = complete(config, found, [(task, case) for task in config.tasks for case in ids[task]])
    formal = formalization(config, arms)
    large = [task for task in config.tasks if formal[config.flag_off][task]["words_in"] >= config.large_words]
    small = [task for task in config.tasks if task not in large]
    models = yaml.safe_load((ROOT / "benchmark/config.yaml").read_text(encoding="utf-8"))["models > dict[run.Model, run.ModelSettings]"]
    if config.model not in models:
        raise SystemExit(f"benchmark/config.yaml has no prices for {config.model}")
    prices = models[config.model]["prices > run.Prices"]
    numbers: dict[str, float | int | str] = {"Model": short(config.model), "LargeWords": config.large_words, "LargeTasks": len(large), "SmallTasks": len(small),
                                             "Margin": config.margin, "Resamples": config.resamples, "Seed": config.seed,
                                             "CachedRatio": prices["input"] / prices["cached_input"]}
    numbers |= compare(config, arms, {"All": config.tasks, "Large": large, "Small": small}, prices)
    for name, made in arms.items():
        numbers |= {f"{macro(name)}{key}": value for key, value in per_arm(config, made, large, small, prices).items()}
        numbers |= {f"{macro(name)}Version": versions[name], f"{macro(name)}Repeats": len(repeats(made))}
    numbers |= versus(config, numbers, arms) | by_task(config, arms) | gate_split(arms, formal)
    for name, books in formal.items():
        for scope, tasks in {"All": config.tasks, "Large": large, "Small": small}.items():
            numbers[f"{macro(name)}{scope}Share"] = 100 * sum(books[t]["words_sent"] for t in tasks) / sum(books[t]["words_in"] for t in tasks)
        numbers[f"{macro(name)}FormalMs"] = mean(book["milliseconds"] for book in books.values())
        for task, book in books.items():
            numbers |= {f"{macro(task, name)}WordsIn": book["words_in"], f"{macro(task, name)}WordsSent": book["words_sent"], f"{macro(task, name)}Markers": book["markers"], f"{macro(task, name)}Ms": book["milliseconds"]}
    macros, task_rows = tables(config, arms, numbers, formal)
    stem = "comparison" if config.prefix == "Cmp" else f"comparison_{config.prefix.lower()}"
    lines = [f"\\newcommand{{\\{config.prefix}{name}}}{{{text(name, value)}}}" for name, value in numbers.items()]
    (HERE / f"{stem}.tex").write_text("\n".join(lines + macros) + "\n", encoding="utf-8")
    found_report = {name: {"version": versions[name], "runs_per_repeat": repeats(made)} for name, made in arms.items()}
    (HERE / f"{stem}.json").write_text(json.dumps({"found": found_report, "large_tasks": large, "small_tasks": small, "numbers": numbers, "tasks": task_rows, "formalization": formal}, indent=1) + "\n", encoding="utf-8")
    figure(config, arms, numbers, formal, large, HERE / f"{stem}_plot.pdf")
    length_figure(config, task_rows, formal, HERE / f"{stem}_length_plot.pdf")
    for name, seen in found_report.items():
        print(f"{name} {seen['version']}: runs per repeat {seen['runs_per_repeat']}, {numbers[f'{macro(name)}Errors']} with an error")
    print(f"wrote {stem}.tex, {stem}.json, {stem}_plot.pdf and {stem}_length_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ComparisonConfig, [str(HERE / "report.yaml"), str(HERE / "comparison.yaml"), *sys.argv[1:]]))
