"""Whether a task in tasks/ may be submitted: the (code) items of write-task's checklist, deterministic, with no
model call.

    ./run.sh check task=<task>

It checks the layout (one skill, env/, exactly use-cases/001.json ... 005.json, each with its
verifiers/verifier_NNN.py, and nothing else in use-cases/ but the cases' files/NNN/); SKILL.md's frontmatter (its
folder's name and a description of 30-200 characters) and its one line `## Output format`, heading a section that
isn't empty; env/ (an exact .python-version, pyproject.toml and a current
uv.lock); that the task's Python passes ruff; that no prompt names the skill, says "skill" or holds machine syntax, and neither
the skill nor a prompt mentions answer.json; and every verifier, run in the task's env/ as in a run (plugins.judge):
it computes EXPECTED in under LIMIT seconds, says right for a made-up run that leaves EXPECTED, literally and with free text around the answer, and says wrong
for the same run with one value changed, naming it.

EXPECTED is the result in the skill's form, so the right run is built from it alone: a list of the lines inside the
final reply's <answer> ... </answer>, {workspace path: text} for the files the agent must leave, or both as
{"answer": lines, "files": {workspace path: text}}. The made-up run's workspace starts with the case's files, as a
run's does; a verifier whose result the task's tools must produce (such as moves played by clicking in an app) may
define ``right_workspace(workspace, expected)``, which makes that result in the made-up run's workspace with those
tools, and is never used when judging a real run.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from omegaconf import MISSING
from slimconfig import Config, load_config

import plugins

HERE = Path(__file__).resolve().parent
# Seconds a verifier may take to load, computing EXPECTED (README.md).
LIMIT = 30
CASES = ["001", "002", "003", "004", "005"]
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


def runs(expected) -> tuple[tuple[str | None, dict[str, str]], tuple[str | None, dict[str, str]], str]:
    """The right run and the wrong one EXPECTED makes, each (its answer's lines or None, the files it leaves), and the word changed."""
    if isinstance(expected, list) and expected and all(isinstance(line, str) for line in expected):
        wrong, word = changed("\n".join(expected))
        return ("\n".join(expected), {}), (wrong, {}), word
    if isinstance(expected, dict) and expected and all(isinstance(name, str) and isinstance(text, str) for name, text in expected.items()):
        last = sorted(expected)[-1]
        text, word = changed(expected[last])
        return (None, expected), (None, {**expected, last: text}), word
    if isinstance(expected, dict) and set(expected) == {"answer", "files"}:
        (answer, _), (wrong, _), word = runs(expected["answer"])
        files = expected["files"]
        if not (isinstance(files, dict) and files and all(isinstance(name, str) and isinstance(text, str) for name, text in files.items())):
            raise ValueError(f"EXPECTED's files must be {{workspace path: text}}, not {files!r}")
        return (answer, files), (wrong, files), word
    raise ValueError(
        f"EXPECTED must be the answer's lines (a nonempty list of str), the files left ({{workspace path: text}}) or both ({{\"answer\": lines, \"files\": files}}), not {expected!r}"
    )


def replies(answer: str | None) -> list[str]:
    """Final replies giving ``answer``: literally, and with free text around it."""
    literal = "Done." if answer is None else f"<answer>\n{answer}\n</answer>"
    return [literal, f"Here is what I found.\n\n{literal}\n\nTell me if you need anything else."]


def made_up(case: plugins.UseCase, reply: str, files: dict[str, str], folder: Path) -> Path:
    """A run folder at ``folder``: its workspace the case's files and then ``files``, its final reply ``reply``."""
    workspace = folder / "workspace"
    workspace.mkdir(parents=True)
    for name, stored in case.files:
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        (workspace / name).write_bytes((plugins.TASKS / case.plugin / stored).read_bytes())
    for name, text in files.items():
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        (workspace / name).write_text(text, encoding="utf-8")
    entries = [{"t": 0, "type": "user_prompt", "content": case.prompt}, {"t": 1, "type": "assistant_message", "content": reply}]
    (folder / "transcript.json").write_text(json.dumps({"entries": entries, "model_calls": []}), encoding="utf-8")
    return folder


# Runs a verifier's right_workspace(workspace, EXPECTED), if it defines one, in its task's env/ as plugins.JUDGE runs it.
RIGHT_WORKSPACE = """
import importlib.util, sys
from pathlib import Path
path = Path(sys.argv[1])
sys.path.insert(0, str(path.parent))
spec = importlib.util.spec_from_file_location(f"verifier_{path.parent.parent.name}_{path.stem}", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
if hasattr(module, "right_workspace"):
    module.right_workspace(Path(sys.argv[2]), module.EXPECTED)
"""


def right_workspace(verifier: Path, environment: Path, run: Path) -> Path:
    """``run``, its workspace given the result the verifier's right_workspace makes with the task's tools, if it defines one."""
    command = [str(environment / "bin" / "python"), "-I", "-c", RIGHT_WORKSPACE, str(verifier), str(run / "workspace")]
    env = {key: value for key, value in os.environ.items() if key in ("PATH", "HOME")}
    completed = subprocess.run(command, cwd=plugins.ROOT, env=env, capture_output=True, text=True)
    if completed.returncode:
        raise RuntimeError(f"its right_workspace failed: {completed.stderr.strip()[-2000:]}")
    return run


def check_verifier(case: plugins.UseCase, verifier: Path, environment: Path, expected) -> str:
    """What the case's verifier says of the wrong run, after it said right for the right ones; a failure otherwise."""
    (answer, files), (wrong_answer, wrong_files), word = runs(expected)
    with tempfile.TemporaryDirectory() as folder:
        for index, reply in enumerate(replies(answer)):
            verdict = plugins.judge(verifier, environment, right_workspace(verifier, environment, made_up(case, reply, files, Path(folder) / f"right-{index}")))["check"]
            if not verdict["correct"]:
                given = "the answer's lines" if files == {} else "the files the agent leaves"
                raise ValueError(f"says wrong for a right run{' with free text around the answer' if index else ''}, taking EXPECTED as {given}: {verdict['reason']}")
        verdict = plugins.judge(verifier, environment, right_workspace(verifier, environment, made_up(case, replies(wrong_answer)[1], wrong_files, Path(folder) / "wrong")))["check"]
    if verdict["correct"]:
        raise ValueError(f"says right for a run with {word!r} changed: {verdict['reason']}")
    if word not in verdict["reason"]:
        raise ValueError(f"does not name {word!r}, the value changed: {verdict['reason']}")
    return verdict["reason"]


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
    if extra := sorted(path.name for path in (folder / "use-cases").iterdir() if path.name not in {f"{case}.json" for case in CASES} | {"files"}):
        problems.append(f"use-cases/ holds more than the cases and files/: {extra}")
    files = folder / "use-cases" / "files"
    if files.is_dir() and (extra := sorted(path.name for path in files.iterdir() if path.name not in CASES or not path.is_dir())):
        problems.append(f"use-cases/files/ holds more than a folder per case: {extra}")
    verified = []
    for case in cases:
        if name.lower() in case.prompt.lower():
            problems.append(f"case {case.id}: the prompt names the skill, {name}")
        if said := SKILL_WORD.findall(case.prompt):
            problems.append(f"case {case.id}: the prompt says {said[0]!r}")
        if "answer.json" in case.prompt:
            problems.append(f"case {case.id}: the prompt mentions answer.json")
        if machine := MACHINE.findall(case.prompt):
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
            verifier = folder / case.verifier
            started = time.monotonic()
            try:
                expected = plugins.judge(verifier, environment)["expected"]
            except (RuntimeError, TypeError) as error:
                problems.append(f"case {case.id}: {error}")
                continue
            if (seconds := time.monotonic() - started) > LIMIT:
                problems.append(f"case {case.id}: {case.verifier} takes {seconds:.1f} seconds to compute EXPECTED, over {LIMIT}")
            try:
                print(f"case {case.id}: EXPECTED in {seconds:.1f} s; a value changed is rejected: {check_verifier(case, verifier, environment, expected)}", flush=True)
            except (RuntimeError, TypeError, ValueError) as error:
                problems.append(f"case {case.id}: {case.verifier} {error}")
    return problems


def main(config: CheckConfig) -> int:
    if config.task is None:
        raise ValueError("task= is required: the task in tasks/ to check")
    problems = check(config.task)
    print("".join(f"\nproblem: {problem}" for problem in problems) or f"\n{config.task} passes every check", flush=True)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(load_config(CheckConfig, [str(HERE / "check.yaml"), *sys.argv[1:]])))
