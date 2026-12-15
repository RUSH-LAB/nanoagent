"""The report's supplemental numbers, those make_numbers.py and mechanism.py don't write: from the same runs, the tasks'
starting files and the JSON Schema Migration validation of 2026-12-14.

    uv run --with matplotlib reports/jv88/assembly.py assembly.validation=<folder>

It reads report.yaml beside it and takes the runs make_numbers.py counts, failing where it fails; it measures the initial
inspection with mechanism.py's rules. The validation's folder is private evidence outside the repository, so report.yaml
doesn't name it and this script fails without it. It writes, beside it:

    assembly_numbers.tex  a macro for every supplemental number the report may state, after \\NumberWord, which prints a
        count of at most ten as the prose writes it, a word, and stops LaTeX on any other

    \\Pilot<Task>Tools, ...Mean, ...Level, ...Hash  the difficulty pilots, the task's Task 0 runs on the pilot harness and
        model: their tool calls in all and per case, the course's difficulty, the task's code hash
    \\Data<Task>Files, ...Single, ...Multiple, ...Min, ...Max  the task's cases: the files they start with, the cases with one
        file and with several, and the fewest and most bytes a case starts with
    \\PilotToolsTotal, \\DataFiles, \\DataMin, \\DataMax, \\AllCases  the same over every case of the tasks
    \\PiInitialOpening  the baseline's initial inspection in its first trial, its Task 0 runs, in mean model calls
    \\FirstPiSqlShare  the searched cases' share of the input tokens of those runs
    \\LoopSpend  the cost of the Task 0 runs that reached the time limit
    \\PiBeforeRecoveryInput, ...Seconds  the baseline's Task 0 runs on the model of its interrupted run, mean input tokens
        and latency with the interrupted run in place of the replacement that counts
    \\RetainedInputSaved, \\RetainedInputPercent  the input tokens the tool's configuration saves per run against the
        baseline without the searched cases, the planned sensitivity analysis, and that saving's share of the baseline's
    \\<Harness><Model>Overlapping  the harness's counted runs on the model that ran while another counted run did
    \\SearchedCases, \\TimedOutRuns  the searched cases; the Task 0 runs that reached the time limit
    \\<Model>WrongFields  the model's Task 0 runs the JSON Schema Migration verifier rejected for a record's keys
    \\TrialOneLeadHours  the hours from the end of the baseline's first trial to the first run of a modified configuration
    \\SmokeCases, \\SmokeRuns  the smoke runs' cases, and their runs: each modified configuration's first, all right, else
        the script fails
    \\SmokeInstructionMin, ...Max, \\SmokeToolMin, ...Max  over the smoke cases, the input tokens the instruction adds to
        the first model call, the prompt's configuration's smoke run against the baseline's first trial, and those the tool
        adds, the tool's smoke run against the prompt's
    \\Smoke<Task><Case>Largest  the bytes of a smoke case's largest starting file
    \\<Task><Case><Tool>ShownFirstCall, ...TrialOneCalls, ...  a described case's runs of the tool's configuration: in how
        many every starting file had been shown after the first call (mechanism.py's rule), and each trial's model calls
    \\JsonChecks, \\JsonPassedOriginal, \\JsonJudged  the validation's checks, those the unchanged suite passed, and the
        answers the adapted suite judged
"""

import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean

from make_numbers import HERE, ReportConfig, effect, interrupted, macro, right, runs, short, show, trials, why
from mechanism import decimal, measured
from slimconfig import load_config

import plugins
from proxy import answer, reported

# The first line of a validation's results.txt; a line for each check follows, "ok" or "NOT" before its first bar.
COUNTED = re.compile(r"(\d+) of (\d+) results are not as wanted \((\d+) answers judged\)")
CHECK = re.compile(r"(ok|NOT) +\|")
# The JSON Schema Migration verifier's reason for a record without the wanted keys (verifiers/migrate.py).
WRONG_KEYS = re.compile(r"record \d+ is .*, expected the keys \[.*\]", re.S)
# The report's prose writes a count of at most ten as a word: \NumberWord{3} prints three, and LaTeX stops on any other.
WORDS = "zero one two three four five six seven eight nine ten".split()
NUMBER_WORD = r"\newcommand{\NumberWord}[1]{\ifcase\numexpr#1\relax " + r"\or ".join(WORDS) + r"\else\errmessage{NumberWord: #1 is no count from zero to ten}\fi}" + "\n"


def start(result: dict) -> datetime:
    return datetime.strptime(result["run"]["started_at"], "%Y%m%dT%H%M%S%f")


def end(result: dict) -> datetime:
    return start(result) + timedelta(seconds=result["efficiency"]["seconds"]["total"])


def first_input(result: dict) -> int:
    """The input tokens of a run's first model call, as the provider reported them."""
    made = json.loads((result["folder"] / "raw/model/calls.jsonl").read_text(encoding="utf-8").splitlines()[0])
    if made["call"] != 1 or made["status"] >= 300:
        raise SystemExit(f"{result['folder'].name}: its first model call wasn't answered")
    return reported(made["path"].split("?")[0], *answer(made, (result["folder"] / "raw/model/001.response").read_bytes()))["prompt_tokens"]


def level(mean: float) -> str:
    """A task's difficulty from its pilots' mean tool calls per case, as announcement/final-project.md defines it."""
    return "Hard" if mean > 4 else "Medium" if mean > 2 else "Easy"


def validated(folder: Path) -> tuple[int, int, int]:
    """A validation run's checks, those as wanted, and the answers judged, from its results.txt."""
    first, *lines = (folder / "results.txt").read_text(encoding="utf-8").splitlines()
    if not (counted := COUNTED.fullmatch(first)):
        raise SystemExit(f"{folder}/results.txt doesn't start by counting its results")
    wrong, checks, judged = map(int, counted.groups())
    marks = [found.group(1) for line in lines if (found := CHECK.match(line))]
    if (len(marks), marks.count("NOT")) != (checks, wrong):
        raise SystemExit(f"{folder}/results.txt lists {len(marks)} checks, {marks.count('NOT')} not as wanted, but counts {checks} and {wrong}")
    return checks, checks - wrong, judged


def numbers(config: ReportConfig) -> str:
    a, c = config.assembly, config.comparison
    if a.validation is None:
        raise SystemExit("give the folder of the JSON Schema Migration validation of 2026-12-14 as assembly.validation=<folder>")
    found = runs(config)

    def task0(task: str, harness: str, model: str) -> list[dict]:
        """A task's Task 0 runs on a harness and model: each case's first."""
        return [found[task, case.id, harness, model][0] for case in plugins.use_cases(task)]

    lines = [f"% Written by assembly.py from the runs in outputs/, the tasks' starting files and {Path(a.validation).name}.\n", NUMBER_WORD]

    def put(named: dict[str, object]) -> None:
        lines.extend(f"\\newcommand{{\\{macro(name)}}}{{{value}}}\n" for name, value in named.items())

    tools, counts, sizes = [], [], []
    for task in config.tasks:
        pilots = task0(task, a.pilot_harness, a.pilot_model)
        made = [r["efficiency"]["tool_calls"] for r in pilots]
        files = []
        for case in plugins.use_cases(task):
            if case.relative:
                raise SystemExit(f"{task} case {case.id}: its dates move with the run, and so does the size of its files")
            files.append(case.inputs(None)[1])
        bytes_of = [sum(map(len, given.values())) for given in files]
        lines.append(f"% {task}, in case order. Tool calls: {', '.join(map(str, made))}.\n")
        put({
            f"Pilot {task} Tools": sum(made), f"Pilot {task} Mean": f"{fmean(made):.2f}", f"Pilot {task} Level": level(fmean(made)), f"Pilot {task} Hash": plugins.task_code_hash(task),
            f"Data {task} Files": sum(map(len, files)), f"Data {task} Single": sum(len(given) == 1 for given in files), f"Data {task} Multiple": sum(len(given) > 1 for given in files),
            f"Data {task} Min": f"{min(bytes_of):,}", f"Data {task} Max": f"{max(bytes_of):,}",
        })
        tools += made
        counts += map(len, files)
        sizes += bytes_of
    put({"Pilot Tools Total": sum(tools), "Data Files": sum(counts), "Data Min": f"{min(sizes):,}", "Data Max": f"{max(sizes):,}", "All Cases": len(sizes)})

    searched = {tuple(case.split()) for case in c.searched}
    first = [r for task in config.tasks for r in task0(task, c.baseline, c.model)]
    inputs = {(r["run"]["task"], r["run"]["case"]): r["efficiency"]["tokens"]["input"] for r in first}
    every = [r for task in config.tasks for harness in config.harnesses for model in config.models for r in task0(task, harness, model)]
    timed_out = [r for r in every if r["result"]["error"] is not None and r["result"]["error"].startswith("timed out after ")]
    stopped = [(key, original) for key, original in interrupted(config) if original and key[2] == c.baseline]
    if len(stopped) != 1:
        raise SystemExit(f"{len(stopped)} interrupted runs of {c.baseline} left a result: the report speaks of one")
    (task, case, harness, model), original = stopped[0]
    before = [original if (r["run"]["task"], r["run"]["case"]) == (task, case) else r for t in config.tasks for r in task0(t, harness, model)]
    kept = effect([r for r in trials(config, found) if r["key"] not in searched], (c.tool, c.baseline), "input")
    put({
        "Pi Initial Opening": decimal(fmean(measured(r, c.tool_name)["opening"] for r in first)),
        "First Pi Sql Share": f"{sum(inputs[key] for key in searched) / sum(inputs.values()):.0%}".replace("%", r"\%"),
        "Loop Spend": f"{sum(r['efficiency']['cost_usd'] for r in timed_out):.2f}",
        "Pi Before Recovery Input": f"{fmean(r['efficiency']['tokens']['input'] for r in before):,.0f}",
        "Pi Before Recovery Seconds": f"{fmean(r['efficiency']['seconds']['total'] for r in before):.1f}",
        "Retained Input Saved": show("input", -kept["difference"]),
        "Retained Input Percent": f"{-kept['change']:.1%}".replace("%", r"\%"),
    })

    counted = sorted((r for made in found.values() for r in made), key=start)
    overlapping = set()
    for at, one in enumerate(counted):
        for later in range(at + 1, len(counted)):
            if start(counted[later]) >= end(one):
                break
            overlapping |= {at, later}
    overlapped = Counter((counted[at]["run"]["harness"], counted[at]["run"]["model"]) for at in overlapping)
    put({f"{harness} {short(model)} Overlapping": overlapped[harness, model] for harness, model in sorted({(key[2], key[3]) for key in found})})
    modified = (c.prompt, c.tool)
    variants = [r for (_, _, harness, model), made in found.items() if harness in modified and model == c.model for r in made]
    put({
        "Searched Cases": len(searched),
        "Timed Out Runs": len(timed_out),
        **{f"{short(model)} Wrong Fields": sum(r["run"]["model"] == model and r["result"]["error"] is None and bool(WRONG_KEYS.fullmatch(why(r))) for r in every) for model in config.models},
        "Trial One Lead Hours": round((min(map(start, variants)) - max(map(end, first))) / timedelta(hours=1)),
    })

    smoke = [tuple(name.split()) for name in a.smoke]
    for harness in modified:
        early = [found[task, case, harness, c.model][0] for task, case in smoke]
        if {r["folder"] for r in sorted((r for r in variants if r["run"]["harness"] == harness), key=start)[: len(smoke)]} != {r["folder"] for r in early}:
            raise SystemExit(f"{harness}'s first runs aren't of {', '.join(a.smoke)}: report.yaml calls those its smoke runs")
        if not all(map(right, early)):
            raise SystemExit(f"a smoke run of {harness} failed: the report says all were right")
    called = {(harness, *key): first_input(found[*key, harness, c.model][0]) for key in smoke for harness in c.harnesses}
    instruction = [called[c.prompt, *key] - called[c.baseline, *key] for key in smoke]
    added = [called[c.tool, *key] - called[c.prompt, *key] for key in smoke]
    put({"Smoke Cases": len(smoke), "Smoke Runs": len(modified) * len(smoke), "Smoke Instruction Min": min(instruction), "Smoke Instruction Max": max(instruction), "Smoke Tool Min": min(added), "Smoke Tool Max": max(added)})
    for task, case in smoke:
        given = next(one for one in plugins.use_cases(task) if one.id == case).inputs(None)[1]
        put({f"Smoke {task} {case} Largest": f"{max(map(len, given.values())):,}"})
    for task, case in (tuple(name.split()) for name in a.described):
        made = found[task, case, c.tool, c.model]
        put({f"{task} {case} {c.tool} Shown First Call": sum(measured(r, c.tool_name)["shown_after"] == 1 for r in made), **{f"{task} {case} {c.tool} Trial {trial} Calls": r["efficiency"]["model_calls"] for trial, r in enumerate(made, 1)}})

    checks, passed, _ = validated(Path(a.validation) / "original-validation")
    adapted = validated(Path(a.validation) / "adapted-validation")
    if adapted[:2] != (checks, checks):
        raise SystemExit(f"the adapted suite passed {adapted[1]} of {adapted[0]} checks: the report says it passed all {checks}")
    put({"Json Checks": f"{checks:,}", "Json Passed Original": f"{passed:,}", "Json Judged": f"{adapted[2]:,}"})
    return "".join(lines)


def main(config: ReportConfig) -> None:
    text = numbers(config)
    (HERE / "assembly_numbers.tex").write_text(text, encoding="utf-8")
    print(f"wrote assembly_numbers.tex in {HERE}: {text.count(chr(92) + 'newcommand')} macros")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
