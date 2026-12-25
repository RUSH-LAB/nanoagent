"""Whether a task in tasks/ may be submitted: the (code) items of write-task's checklist, deterministic, with no
model call.

    ./run.sh check task=<task>

It checks the layout (one skill, env/, exactly use-cases/001.json ... 005.json, each with its
verifiers/verifier_NNN.py, and nothing else in use-cases/ but the cases' files/NNN/ and their apps' data in apps/); that each app loads
the data its case gives it and finds it consistent (apps.load); SKILL.md's frontmatter (its
folder's name and a description of 30-200 characters) and its one line `## Output format`, heading a section that
isn't empty; env/ (an exact .python-version, pyproject.toml and a current
uv.lock); that the task's Python passes ruff; that no prompt names the skill, says "skill" or holds machine syntax, and neither
the skill nor a prompt mentions answer.json; and every verifier, run in the task's env/ as in a run (plugins.judge):
it computes EXPECTED in under LIMIT seconds, says right for a made-up run that leaves EXPECTED, literally and with free text around the answer, and says wrong
for the same run with one value changed, naming it. A relative case (rundate.py) is rendered and checked so on each of
DATES, and its EXPECTED must hold the same answer on each: the same text, but for the dates it holds, which must keep
their distance from the dates the case's placeholders name (canonical).

EXPECTED is the result in the skill's form, so the right run is built from it alone: a list of the lines inside the
final reply's <answer> ... </answer>, {workspace path: text} for the files the agent must leave, or both as
{"answer": lines, "files": {workspace path: text}}; and, when the agent must change an app, "apps": {app: the state it
leaves}, alone or beside "answer" and "files" (whose verifier must also say wrong for a run that left the apps as they
started, and for one with any single change undone). The made-up run's workspace starts with the case's files, and its apps' states are the data they start with, as a
run's do; a verifier whose result the task's tools must produce (such as moves played by clicking in an app) may
define ``right_workspace(workspace, expected)``, which makes that result in the made-up run's workspace with those
tools, and is never used when judging a real run.
"""

import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from omegaconf import MISSING
from slimconfig import Config, load_config

import apps
import plugins
import rundate
import toolsets

HERE = Path(__file__).resolve().parent
# Seconds a verifier may take to load, computing EXPECTED (README.md).
LIMIT = 30
CASES = ["001", "002", "003", "004", "005"]
# The run dates a relative case is checked on: every day of a year, and February 29 of a leap year, so no calendar
# effect (a weekend, a month's length) that changes its answer on some days only goes unseen.
DATES = [date(2027, 1, 1) + timedelta(days=days) for days in range(365)] + [date(2028, 2, 29)]
# How far, in days, a date in EXPECTED may lie from a date the case's placeholders name, for canonical to find it.
REACH = 62
# Code or machine syntax no prompt holds: code blocks, braces, brackets, operators, headings, tables and bullets.
MACHINE = re.compile(r"```|`|[{}\[\]<>=;|\\^~+]|->|^\s*#|^\s*\|.*\|\s*$|^\s*[-*]\s", re.M)
# Each character a changed value takes the next of.
# The word "skill" or "skills", which no prompt says.
SKILL_WORD = re.compile(r"\bskills?\b", re.I)
NEXT = "01234567890abcdefghijklmnopqrstuvwxyzaABCDEFGHIJKLMNOPQRSTUVWXYZA"


@dataclass
class CheckConfig(Config):
    # The task in tasks/ to check.
    task: str | None = MISSING


def changed(text: str) -> tuple[str, str]:
    """``text`` with one value changed, its last digit or, if it has none, its last letter, and the word it is now in."""
    found = list(re.finditer(r"\d", text)) or list(re.finditer(r"[A-Za-z]", text))
    if not found:
        raise ValueError(f"EXPECTED has no digit or letter to change: {text!r}")
    at = found[-1].start()
    text = text[:at] + NEXT[NEXT.index(text[at]) + 1] + text[at + 1:]
    return text, re.search(r"\S*$", text[:at + 1]).group() + re.match(r"\S*", text[at + 1:]).group()


# What a made-up run leaves: its answer's lines or None, its files, and the state of each app it changed.
Left = tuple[str | None, dict[str, str], dict[str, dict]]


def undone(start, end, where: str) -> Iterator[tuple[object, str]]:
    """``end``, JSON the agent makes of ``start``, with one change undone, for each change, and where it is. A list's
    items are matched by their id when all have one, and otherwise by being equal, or by place where as many changed."""
    if isinstance(start, dict) and isinstance(end, dict):
        for key in [*end, *(key for key in start if key not in end)]:
            rest = {name: value for name, value in end.items() if name != key}
            if key not in start:
                yield rest, f"{where}.{key}"
            elif key not in end:
                yield {**end, key: start[key]}, f"{where}.{key}"
            else:
                yield from (({**end, key: part}, at) for part, at in undone(start[key], end[key], f"{where}.{key}"))
    elif isinstance(start, list) and isinstance(end, list):
        by_id = all(isinstance(item, dict) and "id" in item for item in (*start, *end))
        old, new = ([json.dumps(item["id"] if by_id else item, sort_keys=True) for item in items] for items in (start, end))
        for kind, a, b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if kind == "equal" or kind == "replace" and not by_id and b - a == d - c:
                for i, j in zip(range(a, b), range(c, d)):
                    yield from (([*end[:j], part, *end[j + 1:]], at) for part, at in undone(start[i], end[j], f"{where}[{j}]"))
            else:
                yield from (([*end[:j], *end[j + 1:]], f"{where}[{j}]") for j in range(c, d))
                yield from (([*end[:c], start[i], *end[c:]], f"{where}[{i}]") for i in range(a, b))
    elif json.dumps(start) != json.dumps(end):
        yield start, where


def left(started: dict[str, dict], states: dict[str, dict]) -> dict[str, dict]:
    """Every app's state when the agent leaves ``states`` {app: state}: the apps that share an app's data share its state."""
    return {app: next((state for name, state in states.items() if started[name] is data), data) for app, data in started.items()}


def runs(expected, started: dict[str, dict]) -> tuple[Left, list[tuple[Left, str | None, str]]]:
    """The right run EXPECTED makes, and the wrong ones, each with the word changed in it and what it is: one with a value
    changed and, when the agent must change an app, one that left every app as it ``started`` and one with each change
    of a state undone (no word)."""
    if isinstance(expected, dict) and isinstance(states := expected.get("apps"), dict):
        rest = {key: value for key, value in expected.items() if key != "apps"}
        if not states or not all(isinstance(state, dict) for state in states.values()):
            raise ValueError(f"EXPECTED's apps must be {{app: the state it leaves}}, not {states!r}")
        if unknown := set(states) - set(started):
            raise ValueError(f"EXPECTED's apps names {sorted(unknown)}, which the case does not come with")
        if len({id(started[app]) for app in states}) < len(states):
            raise ValueError(f"EXPECTED's apps names apps that share their data, which must be named once: {sorted(states)}")
        (answer, files, _), wrongs = ((None, {}, {}), []) if not rest else runs(next(iter(rest.values())) if len(rest) == 1 and set(rest) <= {"answer", "files"} else rest, started)
        wrongs = [((lines, texts, states), word, what) for (lines, texts, _), word, what in wrongs]
        wrongs.append(((answer, files, {}), None, "that left every app as it started"))
        for app, state in states.items():
            changes = list(undone(started[app], state, app))
            if not changes:
                raise ValueError(f"EXPECTED's apps holds {app} as it started: leave out an app the agent must not change")
            wrongs += [((answer, files, {**states, app: part}), None, f"whose {where} is as it started") for part, where in changes]
        return (answer, files, states), wrongs
    if isinstance(expected, list) and expected and all(isinstance(line, str) for line in expected):
        wrong, word = changed("\n".join(expected))
        return ("\n".join(expected), {}, {}), [((wrong, {}, {}), word, f"with {word!r} changed")]
    if isinstance(expected, dict) and expected and all(isinstance(name, str) and isinstance(text, str) for name, text in expected.items()):
        last = sorted(expected)[-1]
        text, word = changed(expected[last])
        return (None, expected, {}), [((None, {**expected, last: text}, {}), word, f"with {word!r} changed")]
    if isinstance(expected, dict) and set(expected) == {"answer", "files"}:
        (answer, _, _), [((wrong, _, _), word, what)] = runs(expected["answer"], started)
        files = expected["files"]
        if not (isinstance(files, dict) and files and all(isinstance(name, str) and isinstance(text, str) for name, text in files.items())):
            raise ValueError(f"EXPECTED's files must be {{workspace path: text}}, not {files!r}")
        return (answer, files, {}), [((wrong, files, {}), word, what)]
    raise ValueError(
        f"EXPECTED must be the answer's lines (a nonempty list of str), the files left ({{workspace path: text}}) or both ({{\"answer\": lines, \"files\": files}}), maybe with \"apps\", not {expected!r}"
    )


def replies(answer: str | None) -> list[str]:
    """Final replies giving ``answer``: literally, and with free text around it."""
    literal = "Done." if answer is None else f"<answer>\n{answer}\n</answer>"
    return [literal, f"Here is what I found.\n\n{literal}\n\nTell me if you need anything else."]


def made_up(case: plugins.UseCase, today: date | None, reply: str, files: dict[str, str], states: dict[str, dict], folder: Path) -> Path:
    """A run folder at ``folder`` of a run on ``today``: its workspace the case's files, as the agent gets them, and
    then ``files``, its final reply ``reply``, and its apps' states the data they start with but for ``states``."""
    workspace = folder / "workspace"
    workspace.mkdir(parents=True)
    prompt, given = case.inputs(today)
    for name, data in given.items():
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        (workspace / name).write_bytes(data)
    for name, text in files.items():
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        (workspace / name).write_text(text, encoding="utf-8")
    for app, state in left(case.app_data(today), states).items():
        (folder / "apps" / app).mkdir(parents=True)
        (folder / "apps" / app / "state.json").write_text(json.dumps(state), encoding="utf-8")
        (folder / "apps" / app / "calls.jsonl").touch()
    entries = [{"t": 0, "type": "user_prompt", "content": prompt}, {"t": 1, "type": "assistant_message", "content": reply}]
    (folder / "transcript.json").write_text(json.dumps({"entries": entries, "model_calls": []}), encoding="utf-8")
    return folder


def check_verifier(case: plugins.UseCase, dates: list[date | None], verifier: Path, environment: Path) -> str:
    """The case's verifier on each of ``dates`` (a relative case's run dates, or [None]), in two processes: it
    computes EXPECTED in under LIMIT seconds, says right for the right runs EXPECTED makes and wrong for the run with
    one value changed, naming it, and for those that left the apps as they started or with one change undone when EXPECTED changes them; and a relative case's answer is the same on every date (canonical). What it says
    of the first wrong run; a failure (ValueError) otherwise."""
    judged = plugins.judge_all(verifier, environment, [(today, None, False) for today in dates])
    jobs, claims, answers = [], [], {}  # claims: for each job, whether it is right, what a verdict otherwise says, and the word changed in it
    with tempfile.TemporaryDirectory() as scratch:
        for today, result in zip(dates, judged):
            if result["seconds"] > LIMIT:
                raise ValueError(f"takes {result['seconds']:.1f} seconds to compute EXPECTED{on(today)}, over {LIMIT}")
            started = case.app_data(today)
            (answer, files, states), wrongs = runs(result["expected"], started)
            apps.load(left(started, states), today or date.today())
            folder = Path(scratch) / str(today)
            given = "the files the agent leaves" if files else "the answer's lines" if answer else "the apps' states"
            for index, reply in enumerate(replies(answer)):
                jobs.append((today, made_up(case, today, reply, files, states, folder / f"right-{index}"), True))
                claims.append((True, f"says wrong{on(today)} for a right run{' with free text around the answer' if index else ''}, taking EXPECTED as {given}", None))
            for index, ((wrong_answer, wrong_files, wrong_states), word, what) in enumerate(wrongs):
                jobs.append((today, made_up(case, today, replies(wrong_answer)[1], wrong_files, wrong_states, folder / f"wrong-{index}"), True))
                claims.append((False, f"says right{on(today)} for a run {what}", word))
            if today is not None:
                answers.setdefault(canonical(case, today, result["expected"]), today)
        verdicts = [result["check"] for result in plugins.judge_all(verifier, environment, jobs)]
    for (today, _, _), (right, otherwise, word), verdict in zip(jobs, claims, verdicts):
        if verdict["correct"] != right:
            raise ValueError(f"{otherwise}: {verdict['reason']}")
        if word is not None and word not in verdict["reason"]:
            raise ValueError(f"does not name {word!r}{on(today)}, the value changed: {verdict['reason']}")
    if len(answers) > 1:
        shown = "; ".join(f"on {today}: {answer[:300]}" for answer, today in list(answers.items())[:2])
        raise ValueError(f"gives an answer that changes with the run's date, beyond the dates it holds moving with the run: {shown}")
    seconds = max(result["seconds"] for result in judged)
    within = "" if dates == [None] else f" on each of {len(dates)} run dates ({dates[0]} to {dates[-2]}, and {dates[-1]})"
    return f"EXPECTED in {seconds:.1f} s; right runs pass and a value changed is rejected{within}: {verdicts[2]['reason']}"


def stored_texts(case: plugins.UseCase) -> list[str]:
    """A relative case's prompt, files and apps' data as stored, placeholders and all."""
    return [case.prompt, *((plugins.task_folder(case.plugin) / stored).read_text(encoding="utf-8") for _, stored in (*case.files, *case.apps))]


def canonical(case: plugins.UseCase, today: date, expected) -> str:
    """A relative case's EXPECTED on ``today``, as JSON with each date it holds (written in ISO or a format of the
    case's placeholders that names a month, year or weekday) replaced by its distance from the nearest date a
    placeholder names, so the same answer reads the same on every run date."""
    texts = stored_texts(case)
    found = [placeholder for text in texts for placeholder in rundate.placeholders(text)]
    forms = {form for _, form in found if re.search(r"%(?:[YyBbAa]|-?m)", form)} | {"%Y-%m-%d"}
    names: dict[str, tuple[tuple[int, int], str]] = {}
    for index, steps in enumerate(dict.fromkeys(steps for steps, _ in found)):
        anchor = rundate.day(steps, today)
        for shift in range(-REACH, REACH + 1):
            for form in forms:
                written, rank = rundate.formatted(anchor + timedelta(days=shift), form), (abs(shift), index)
                if written not in names or rank < names[written][0]:
                    names[written] = (rank, f"<{steps}{shift:+d}d|{form}>")
    text = json.dumps(expected, sort_keys=True)
    if not names:
        return text  # no placeholder, a problem check() reports
    pattern = re.compile("|".join(map(re.escape, sorted(names, key=len, reverse=True))))
    return pattern.sub(lambda written: names[written.group()][1], text)


def on(today: date | None) -> str:
    return "" if today is None else f" on {today} ({rundate.formatted(today, '%a')})"


def check(task: str) -> list[str]:
    """Every problem of the task, in the order of write-task's checklist; none when it may be submitted."""
    folder = plugins.task_folder(task)
    problems = []
    skills = sorted((folder / "skill").glob("*/SKILL.md"))
    if len(skills) != 1:
        return [f"skill/ must hold exactly one <name>/SKILL.md, not {len(skills)}"]
    text, name = skills[0].read_text(encoding="utf-8"), skills[0].parent.name
    try:
        front = plugins.skill_frontmatter(text)
        if front["name"] != name:
            problems.append(f"SKILL.md's name is {front['name']!r}, not its folder's, {name!r}")
        if not 30 <= len(front["description"]) <= 200:
            problems.append(f"SKILL.md's description has {len(front['description'])} characters, not 30-200")
    except ValueError as error:
        problems.append(str(error))
    if "answer.json" in text:
        problems.append("SKILL.md mentions answer.json")
    lines = text.splitlines()
    if len(headings := [at for at, line in enumerate(lines) if line == "## Output format"]) != 1:
        problems.append(f"SKILL.md must have exactly one line '## Output format', not {len(headings)}")
    else:
        section = []
        for line in lines[headings[0] + 1:]:
            if re.match(r"#{1,2} ", line):
                break
            section.append(line)
        if not "".join(section).strip():
            problems.append("SKILL.md's ## Output format section is empty")

    env, current = folder / "env", False
    if missing := [file for file in (".python-version", "pyproject.toml", "uv.lock") if not (env / file).is_file()]:
        problems.append(f"env/ has no {', '.join(missing)}")
    else:
        if not re.fullmatch(r"\d+\.\d+\.\d+\n?", (env / ".python-version").read_text(encoding="utf-8")):
            problems.append("env/.python-version must name one exact Python, such as 3.13.17")
        uv = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "UV_PYTHON_DOWNLOADS": "never"}
        locked = subprocess.run(["uv", "lock", "--check", "--offline"], cwd=env, env=uv, capture_output=True, text=True)
        current = not locked.returncode
        if not current:
            problems.append(f"env/uv.lock is not current with pyproject.toml (run uv lock in env/): {locked.stderr.strip()[-500:]}")
    linted = subprocess.run([str(Path(sys.executable).parent / "ruff"), "check", "--quiet", "--output-format", "concise", str(folder)], cwd=plugins.ROOT, capture_output=True, text=True)
    if linted.returncode:
        problems.append(f"ruff finds problems in the task's Python:\n{linted.stdout.strip()}")

    try:
        cases = plugins.use_cases(task)
    except ValueError as error:
        return [*problems, str(error)]
    if [case.id for case in cases] != CASES:
        return [*problems, f"use-cases/ must hold exactly 001.json ... 005.json, not {[case.id + '.json' for case in cases]}"]
    if extra := sorted(path.name for path in (folder / "use-cases").iterdir() if path.name not in {f"{case}.json" for case in CASES} | {"files", "apps"}):
        problems.append(f"use-cases/ holds more than the cases, files/ and apps/: {extra}")
    data = {path.relative_to(folder) for path in (folder / "use-cases" / "apps").rglob("*") if path.is_file()}
    if taken := sorted({app for case in cases for app, _ in case.apps} & set(toolsets.TOOLSETS)):
        problems.append(f"apps named as a toolset of Hermes, which would offer its own tools instead: {taken}")
    named = {stored for case in cases for _, stored in case.apps}
    for stored in list(named):
        plugins.filled(json.loads((folder / stored).read_text(encoding="utf-8")), lambda path: named.add(Path("use-cases/apps") / path))
    if extra := sorted(map(str, data - named)):
        problems.append(f"use-cases/apps/ holds data no case names: {extra}")
    files = folder / "use-cases" / "files"
    if files.is_dir() and (extra := sorted(path.name for path in files.iterdir() if path.name not in CASES or not path.is_dir())):
        problems.append(f"use-cases/files/ holds more than a folder per case: {extra}")
    verified = []
    for case in cases:
        # A relative case's prompt as the agent gets it, rendered on each of DATES.
        try:
            prompts = [case.inputs(today)[0] for today in DATES] if case.relative else [case.prompt]
        except ValueError as error:
            problems.append(f"case {case.id}: {error}")
            continue
        if case.relative and not any(rundate.placeholders(text) for text in stored_texts(case)):
            problems.append(f"case {case.id}: its dates are relative, but neither its prompt, its files nor its apps' data hold a placeholder")
        try:
            for today in (DATES if case.relative else [date.today()]) if case.apps else []:
                apps.load(case.app_data(today), today)
        except (ValueError, KeyError, TypeError) as error:
            problems.append(f"case {case.id}{on(today)}: {error}")
            continue
        prompt = prompts[0]
        if name.lower() in prompt.lower():
            problems.append(f"case {case.id}: the prompt names the skill, {name}")
        if said := SKILL_WORD.findall(prompt):
            problems.append(f"case {case.id}: the prompt says {said[0]!r}")
        if "answer.json" in prompt:
            problems.append(f"case {case.id}: the prompt mentions answer.json")
        if machine := MACHINE.findall(prompt):
            problems.append(f"case {case.id}: the prompt holds machine syntax: {machine}")
        if case.verifier != Path(f"verifiers/verifier_{case.id}.py") or not (folder / case.verifier).is_file():
            problems.append(f"case {case.id}: its verifier must be verifiers/verifier_{case.id}.py, not {case.verifier}")
        else:
            verified.append(case)
    if not current:
        return problems

    # The verifiers run in the task's env/, as in a run (plugins.judge).
    with tempfile.TemporaryDirectory() as scratch:
        environment = Path(scratch) / "venv"
        try:
            plugins.env_sync(env, environment, offline=False)
        except RuntimeError as error:
            return [*problems, str(error)]
        for case in verified:
            started = time.monotonic()
            try:
                said = check_verifier(case, DATES if case.relative else [None], folder / case.verifier, environment)
            except (RuntimeError, TypeError, ValueError) as error:
                problems.append(f"case {case.id}: {case.verifier} {error}")
                continue
            print(f"case {case.id} ({time.monotonic() - started:.0f} s): {said}", flush=True)
    return problems


def main(config: CheckConfig) -> int:
    if config.task is None:
        raise ValueError("task= is required: the task in tasks/ to check")
    problems = check(config.task)
    print("".join(f"\nproblem: {problem}" for problem in problems) or f"\n{config.task} passes every check", flush=True)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(load_config(CheckConfig, [str(HERE / "check.yaml"), *sys.argv[1:]])))
