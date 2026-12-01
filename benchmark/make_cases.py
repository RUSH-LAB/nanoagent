"""Make the benchmark's cases, one per student plugin (submissions/<plugin>/): cases/<plugin>.json; and make a
task, tasks/<plugin>/, from a plugin's cases.

    ./run.sh make_cases                          # check the cases files, make the missing ones
    ./run.sh make_cases 'only=[bill-split]'
    ./run.sh make_cases 'move=[av-coin-change,paraphrase-check]' workers=4   # make these tasks

A plugin is benchmarked by one task: its first agent task whose reference tool is set, else its first
decide task, else its first agent task without a reference, else its first tool task. For every plugin
with no cases file and no task, a model proposes one input to answer
and the `context` a coding agent without the plugin's tools needs; code decides whether it is kept.

The model sees the task's manifest entry, schemas, instructions, README and the plugin's source. Its
proposal is kept only when the input builds as the task's input type and, for a task a tool pins, that
tool answers it, pinned exactly as run.py pins it. For a task no tool pins, or whose reference's output
is not the task's output, the model also proposes the answer and the files the agent writes beside it
({relative path: exact content}, such as a report the output names). Code writes them into a fresh
workspace with answer.json: the verifier must accept that, and reject a copy with one value changed (in
the answer or in a file); and the context must name each file's path and every key of a JSON file. The model may also name calls to the task's data tools (its tools, other than its reference, that
DATA_TOOLS names: pure reads) on its input: code makes each call as it pins the reference and shows the
model their outputs; once the model keeps only calls it has seen, code appends each with its verbatim JSON
output to the case's context under DATA_HEADING. The model never writes that data. A call that fails,
leaves a file in its workspace or names a tool that is no data tool rejects the proposal.

The case's data must cover what the reference reads. Code traces the reference's call and each data
call (tracer/sitecustomize.py, loaded into the plugin's server): every call to a data tool's
implementation or a plugin function it reaches, with its arguments, and every plugin data file opened.
Each of the reference's reads must be one a data call also made, or, for a function call, have every
value of its arguments in the case's input, call arguments or outputs. Otherwise the proposal is
rejected; when the plugin's reads cannot be traced, the task is entered as having a bug.

Otherwise the error goes back to the model, up to `attempts` proposals; a task with none kept, or a
plugin that cannot be readied, gets a cases file with its bug instead, and is never tried again.

A task a tool pins also needs an answer a coding agent can give without the plugin's tools: the
verifier must accept the pinned answer itself, kept to the task's output fields, in a fresh, empty
workspace. When it rejects it, the task is entered as having a bug: it needs the plugin's tools. When
the pinned answer is no task output, the case is kept and listed as not checkable. Every existing
cases file is checked so first, without a model or a harness: one that fails is entered as a bug.
Each cases file keeps the plugin version it was checked at, and is not checked again at that version
unless `recheck` is set. A case with data is checked by the same rules as a new one.
"""

import ast
import asyncio
import base64
import contextvars
import hashlib
import gzip
import json
import os
import pprint
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from decimal import Decimal, InvalidOperation
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from omegaconf import MISSING
from openai import OpenAI
from slimconfig import Config, build_output, load_config, load_output, output_schema, write_output

import plugins
from plugins import Cases, pin, reference_tool, verify_task

HERE = Path(__file__).resolve().parent
# The plugin's files the model reads, by suffix, and what it never reads.
SOURCE_SUFFIXES = {".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt", ".csv"}
NOT_SOURCE = {"uv.lock", ".env", "LICENSE"}
NEEDS_TOOLS = "needs the plugin's tools: the verifier rejects the reference's own answer in an empty workspace: "
# Why a pinned task is not checked: its reference's output, kept to the task's output fields, is no task output.
UNCHECKABLE = "unchecked: the reference's output is not a task output"
# What a case's context ends with when it carries data tool outputs: then each call as `<tool> <arguments>:`
# and its output on the next line, both JSON.
DATA_HEADING = "The data for this case: each call below, with its arguments, and its output, verbatim JSON."
# The data tools: pure reads, by name prefix (ending in "_") or whole name.
DATA_TOOLS = ("get_", "read_", "list_", "search_", "find_", "probe", "connect", "exact_lookup", "bloom_query")
NOT_COVERED = "case data does not cover what the reference uses: "
# What a case's context holds, before DATA_HEADING, when the reference reads plugin data files no data call
# covers: then each file as `=== <path> ===` and its content on the next lines. They are general (the same for every
# case, such as a table of atomic weights), so the skill gives them verbatim.
REFERENCE_HEADING = "The task's reference data, which the skill gives verbatim: each file below by its path, then its content."
# The most characters of reference data a SKILL.md carries; more goes in resource files.
REFERENCE_CHARS = 20000
# What a case's context holds, before DATA_HEADING, when the task's data is too big for a prompt or a SKILL.md:
# then each line a plugin file (a path in its source) that the task ships, verbatim, as a file of its skill's
# folder (a Python data module as its literal constants in JSON).
RESOURCE_HEADING = "The task's resource files, which its skill folder carries: each line below a plugin file it ships."
# What a case's context holds, before DATA_HEADING, when its workspace starts with files: the JSON list of what
# makes them, each {"tool", "arguments"} (a call made in a fresh workspace, such as a seeded generator) or
# {"file": <plugin path>} (copied to the same path).
INPUTS_HEADING = "The files this case's workspace starts with, made by these calls and copies (JSON):"
# The most bytes a resource file may hold.
RESOURCE_BYTES = 5_000_000
# Text that is code: it starts with a Python definition or import, or an SQL statement.
# Code anywhere in a text (a resource holding implementations).
CODE_TEXT = re.compile(r"(?m)^\s*(def |class |lambda\b)|\bdef \w+\(")
CODE = re.compile(r"\s*(def |class |import |from \w+ import |\w+\s*=\s*lambda\b|(?i:select|with|insert|update|delete)\s)")
# A word of a string: a capitalized word, a lowercase run or a digit run ("C3H8" is C, 3, H, 8).
TOKEN = re.compile(r"[A-Z][a-z]*|[a-z]+|[0-9]+")


class Untraceable(Exception):
    """The plugin's reads cannot be traced."""


@dataclass
class MakeCasesConfig(Config):
    only: list[str] | None = MISSING
    # Plugins with kept cases to make tasks of (tasks/<plugin>/, see plugins.py), and the model's request for a skill's
    # general how-to, with the task's {description}, {instructions}, a case's {context} and the answer's {fields}.
    move: list[str] = MISSING
    # Plugins entered as having a bug to make again under these rules, ignoring the bug: a fresh case, then its task.
    remake: list[str] = MISSING
    # Re-render every made task's answer shape (placeholders of numbers, booleans and nullable values without
    # quotes) and its working-directory wording, from its contract's types; nothing else of a skill changes.
    reshape: bool = MISSING
    skill_prompt: str = MISSING
    # The model's request for a case's prompt, with the task's {skill} name and {description} and the case's {data}.
    case_prompt: str = MISSING
    # The model's request for a case's answer when no reference tool gives the task's output, with the task's
    # {description}, {instructions}, {output_schema} and plugin {source}, and the case's {context}, {input},
    # {data} and {reference}: the files it writes beside answer.json and other answers as correct.
    answer_prompt: str = MISSING
    # The model's request for other answers as correct as a pinned one: the task's {description} and
    # {instructions}, the case's {context}, {data} and {answer}.
    others_prompt: str = MISSING
    # The model's request for a check(workspace) of a case with several correct answers: the task's
    # {description}, {instructions} and plugin {verifier} source, the case's {context}, {data}, {expected}
    # (one correct answer) and {others} (the other answers the plugin's verifier accepts).
    check_prompt: str = MISSING
    model: str = MISSING
    input_price: float = MISSING
    output_price: float = MISSING
    max_tokens: int = MISSING
    read_timeout: float = MISSING
    # OpenRouter's reasoning effort for the model (low, medium, high), or null for the model's own.
    reasoning_effort: str | None = MISSING
    attempts: int = MISSING
    workers: int = MISSING
    # Check every existing cases file, not only those whose plugin moved past the version they were checked at.
    recheck: bool = MISSING
    timeout: float = MISSING
    sync_timeout: float = MISSING
    file_chars: int = MISSING
    source_chars: int = MISSING
    # The model's instructions, with {today} filled in, and its request, with the task filled in, its
    # {data_tools}, and {pinning}: pinned_by, with the tool that pins the answer, or unpinned, for a task no tool pins.
    system_prompt: str = MISSING
    prompt: str = MISSING
    pinned_by: str = MISSING
    unpinned: str = MISSING
    # Added to pinned_by when the reference's output is not the task's output.
    unanswered: str = MISSING
    # Added when the model proposes the answer: the files it writes beside it.
    answer_files: str = MISSING
    # Told to the model with the outputs of the data calls it named for the first time.
    data_shown: str = MISSING


def cases_file(plugin: str) -> Path:
    return plugins.CASES / f"{plugin}.json"


def enter_bug(plugin: str, task: str, version: str, reason: str) -> None:
    write_output(str(cases_file(plugin)), Cases(plugin=plugin, task=task, version=version, bug=reason, context=None, answer=[], refuse=[]))
    print(f"{plugin} · {task}: entered as having a bug: {reason[:300]}", flush=True)


class Spend:
    """The model's tokens and cost over every call, from every worker."""

    def __init__(self, config: MakeCasesConfig) -> None:
        self.config, self.lock = config, threading.Lock()
        self.input_tokens = self.output_tokens = 0

    def add(self, usage: Any) -> None:
        with self.lock:
            self.input_tokens += usage.prompt_tokens
            self.output_tokens += usage.completion_tokens

    @property
    def cost(self) -> float:
        return (self.input_tokens * self.config.input_price + self.output_tokens * self.config.output_price) / 1e6


def source_text(root: Path, config: MakeCasesConfig) -> str:
    """The plugin's files for the model: manifest, README and contract first, then the rest (tests last),
    each file and the whole cut to the config's lengths."""
    first = [root / plugins.MANIFEST, root / "README.md", root / plugins.CONTRACT]
    rest = sorted(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path not in first
        and path.suffix in SOURCE_SUFFIXES
        and path.name not in NOT_SOURCE
        and not any(part.startswith(".") or part in {"ui", "product"} for part in path.relative_to(root).parts[:-1])
    )
    rest.sort(key=lambda path: path.relative_to(root).parts[0] == "tests")
    listing = sorted(path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts))
    parts, total = ["=== the plugin's files (every path; only these exist) ===\n" + "\n".join(listing) + "\n"], 0
    for path in [path for path in first if path.is_file()] + rest:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if len(text) > config.file_chars:
            text = text[: config.file_chars] + f"\n... ({len(text) - config.file_chars} more characters cut)"
        block = f"=== {path.relative_to(root)} ===\n{text}\n"
        if total + len(block) > config.source_chars:
            parts.append(f"=== {path.relative_to(root)} (left out: the source budget is spent) ===\n")
            continue
        parts.append(block)
        total += len(block)
    return "".join(parts)


def proposal(text: str, keys: set[str]) -> dict[str, Any]:
    """The model's reply: one JSON object (maybe in a code fence) with exactly ``keys``."""
    fenced = re.fullmatch(r"\s*```(?:json)?\s*(.*?)\s*```\s*", text, re.S)
    value = json.loads(fenced.group(1) if fenced else text)
    if not isinstance(value, dict):
        raise ValueError(f"the reply must be one JSON object with exactly the keys {sorted(keys)}, not a {type(value).__name__}")
    if set(value) != keys:
        raise ValueError(f"the reply must be one JSON object with exactly the keys {sorted(keys)}: it has the extra keys {sorted(set(value) - keys)} and lacks {sorted(keys - set(value))}")
    for key in keys - {"context", "calls", "runs", "resources", "inputs"}:
        if not isinstance(value[key], dict):
            raise ValueError(f'"{key}" must be a JSON object')
    for key in keys & {"calls", "runs"}:
        calls = value[key]
        if not isinstance(calls, list) or not all(isinstance(call, dict) and set(call) == {"tool", "arguments"} and isinstance(call["arguments"], dict) for call in calls):
            raise ValueError(f'"{key}" must be a list of objects with exactly the keys "tool" and "arguments" (an object)')
    if "inputs" in keys and (not isinstance(value["inputs"], list) or not all(isinstance(entry, dict) for entry in value["inputs"])):
        raise ValueError('"inputs" must be a list of {"tool", "arguments"} calls and {"file"} copies')
    if "resources" in keys and (not isinstance(value["resources"], list) or not all(isinstance(path, str) for path in value["resources"])):
        raise ValueError('"resources" must be a list of the plugin\'s file paths')
    if not isinstance(value["context"], str) or not value["context"].strip():
        raise ValueError('"context" must be a nonempty string')
    return value | {"context": value["context"].strip()}


def mutations(value: Any) -> Iterator[Any]:
    """Copies of ``value`` each with one leaf made wrong: a number plus one, and doubled plus one (beyond any
    tolerance), a string with a suffix, a boolean flipped, a nonempty list without its last item."""
    if isinstance(value, bool):
        yield not value
    elif isinstance(value, int | float):
        yield value + 1
        if value * 2 + 1 not in (value, value + 1):  # beyond a tolerance, such as within 5%; -1 maps to itself
            yield value * 2 + 1
    elif isinstance(value, str):
        yield value + " (wrong)"
        if CODE.match(value) and "\n" in value.strip():
            yield value.strip().splitlines()[0] + "\n    pass\n"  # code whose body does nothing
    elif isinstance(value, list):
        if value:
            yield value[:-1]
        for index, item in enumerate(value):
            for wrong in mutations(item):
                yield [*value[:index], wrong, *value[index + 1 :]]
    elif isinstance(value, dict):
        for key, item in value.items():
            for wrong in mutations(item):
                yield value | {key: wrong}


# A binary file's content in a files mapping: this tag, then its bytes in base64.
BINARY = "\x00base64:"


# A file the agent removes (an input moved away): absent from its workspace, EXPECTED holds it as None.
DELETED = "\x00deleted"


def as_content(data: bytes) -> str:
    """Bytes as a files mapping's content: UTF-8 text as it is, any other bytes as a BINARY entry."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return BINARY + base64.b64encode(data).decode()


def placed_files(manifest, task, arguments: dict[str, Any], reference: dict[str, Any]) -> dict[str, str] | None:
    """For a reference that pins where each kept input file must end up ({sha256, path} rows), the agent's files
    that put them there: each input file of that sha256 copied to its path, every other input file under the same
    root removed. The root is the inputs' folder or one above it, the first the student's verifier accepts."""
    if output_schema(task.output_type).get("properties"):
        return None  # only for a task whose answer is the agent's files alone
    rows = [row for value in reference.values() if isinstance(value, list) for row in value if isinstance(row, dict) and {"sha256", "path"} <= set(row)]
    inputs = plugins.CASE_FILES.get()
    if not rows or not inputs:
        return None
    by_digest = {hashlib.sha256(content).hexdigest(): content for content in inputs.values()}
    if any(row["sha256"] not in by_digest for row in rows):
        return None
    common = Path(*Path(next(iter(inputs))).parts[:-1])
    for name in inputs:
        while not Path(name).is_relative_to(common):
            common = common.parent
    for root in [common, *common.parents]:
        prefix = "" if str(root) == "." else f"{root.as_posix()}/"
        placed = {f"{prefix}{row['path']}": by_digest[row["sha256"]] for row in rows}
        files = {name: as_content(content) for name, content in placed.items()}
        files |= {name: DELETED for name in inputs if name.startswith(prefix) and name not in placed}
        if plugin_accepts(manifest, task, arguments, reference, {}, files):
            return files
    return None


def proposed_files(files: dict[str, Any]) -> dict[str, str]:
    """A proposal's files as contents: text as it is, {"copy": <an input file>} as that file's bytes (a file the
    agent moves or copies), and null as an input file the agent removes (DELETED)."""
    inputs = plugins.CASE_FILES.get()
    found = {}
    for name, content in files.items():
        if content is None:
            if name not in inputs:
                raise ValueError(f'"files": {name} is null (removed), but it is no input file')
            found[name] = DELETED
        elif isinstance(content, dict) and set(content) == {"copy"}:
            if content["copy"] not in inputs:
                raise ValueError(f'"files": {name} copies {content["copy"]!r}, which is no input file (they are: {sorted(inputs)[:20]})')
            found[name] = as_content(inputs[content["copy"]])
        else:
            found[name] = content
    return found


def file_bytes(content: str) -> bytes:
    """A files mapping's content as the bytes of the file: text as UTF-8, a BINARY entry decoded."""
    return base64.b64decode(content[len(BINARY):]) if content.startswith(BINARY) else content.encode("utf-8")


def written(workspace: Path, answer: dict[str, Any], files: dict[str, str]) -> Path:
    """``workspace`` holding the case's inputs, then the files and the answer as answer.json, as an agent writes them."""
    plugins.seeded(workspace)
    for name, content in files.items():
        if content == DELETED:
            (workspace / name).unlink(missing_ok=True)
            continue
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        (workspace / name).write_bytes(file_bytes(content))
    (workspace / "answer.json").write_text(json.dumps(answer), encoding="utf-8")
    return workspace


def stored_text(root: Path) -> str:
    """The text of the plugin's data files (files under src/ that are not code): what a reference can read
    that an agent cannot, unless the case gives it."""
    files = [path for path in (root / "src").rglob("*") if path.is_file() and path.suffix not in {".py", ".pyc"}]
    return "\n".join((gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()).decode("utf-8", "replace") for path in files)


def derived(text: str, given: str) -> bool:
    """Whether every word of ``text`` is a word of ``given`` (the case's input and data): a transformation the
    agent computes from what it is given (a repaired JSON), not words it could not know."""
    words = set(re.findall(r"\w+", given.lower()))
    return all(word in words for word in re.findall(r"\w+", text.lower()))


LIVE_NOTE = """

This plugin reaches the network ({hosts}), so a case of it may be LIVE: the coding agent fetches what the answer
holds itself. A live case has no data call whose output already holds an answer text, and its context gives only
the input's own reference (such as a paper's id or exact title, cased as the source writes it) and what to do
with it (the rule that forms each path, such as <destination>/<arxiv id>), never a fetched value (a date, an id
the input lacks). A file a tool downloads is made by your "runs" (a call of that tool), never written in
"files". For example: "calls": [], "runs": [{{"tool": "<the tool that downloads it>", "arguments": {{"<its id>": "...",
"<where>": "..."}}}}], "files": {{}}, the input naming the thing to fetch."""


def fetched_in_data(manifest, answer: dict[str, Any], outputs: dict[str, Any], live: bool = False, context: str = "", arguments: dict[str, Any] | None = None) -> None:
    """For a task that reaches the network, the agent fetches what the answer holds: refuse data calls whose
    outputs already hold an answer text of four words or more (a paper's title), which the prompt would carry;
    and for a live case (no data calls, no inputs), a context holding any answer text the input does not."""
    if not manifest.hosts:
        return
    given_input = json.dumps(arguments or {}, ensure_ascii=False).lower()  # whatever its case
    inputs = [value.lower() for value in leaves(arguments or {}) if isinstance(value, str) and len(value) > 3]
    # A text built on the input's own reference (papers/<the given id>) is no fetched value.
    if live and (held := sorted(text for text in leaves(answer) if isinstance(text, str) and len(text) > 3 and text in context and text.lower() not in given_input and not any(value in text.lower() for value in inputs))):
        raise ValueError(f"the context gives the answer's {held[0]!r}: in a live case the agent fetches it, so the context gives only the input's reference (such as a title or a query) and what the agent must do")
    given = json.dumps(list(outputs.values()), ensure_ascii=False)
    if held := sorted(text for text in leaves(answer) if isinstance(text, str) and len(text.split()) >= 4 and text in given):
        raise ValueError(f"the data calls already give the answer's {held[0]!r}: in a task that reaches the network the agent fetches it, so name no data call that holds it")


def structured(text: str) -> bool:
    """Whether ``text`` is a JSON object or list, or JSON Lines of objects (a call ledger): a record built by
    rules, not prose."""
    try:
        return isinstance(json.loads(text), dict | list)
    except ValueError:
        pass
    try:
        lines = [line for line in text.splitlines() if line.strip()]
        return bool(lines) and all(isinstance(json.loads(line), dict) for line in lines)
    except ValueError:
        return False


def json_keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        return set(value).union(*map(json_keys, value.values()))
    if isinstance(value, list):
        return set().union(*map(json_keys, value))
    return set()


def file_copies(files: dict[str, str]) -> Iterator[dict[str, str]]:
    """Copies of ``files`` each with one value of one file made wrong: a JSON file's leaf, a JSON Lines file's
    leaf in one line (every copy still JSON Lines), else its text."""
    for name, content in files.items():
        if content == DELETED:
            yield {key: value for key, value in files.items() if key != name}  # kept, not removed
            continue
        if content.startswith(BINARY):
            yield files | {name: BINARY + base64.b64encode(file_bytes(content) + b"(wrong)").decode()}
            continue
        lines = content.splitlines()
        if name.endswith(".jsonl") and lines:
            parsed_lines = [json.loads(line) for line in lines]
            for index, line in enumerate(parsed_lines):
                for wrong in mutations(line):
                    changed = [json.dumps(entry, ensure_ascii=False) for entry in parsed_lines[:index] + [wrong] + parsed_lines[index + 1:]]
                    yield files | {name: "\n".join(changed) + ("\n" if content.endswith("\n") else "")}
            continue
        try:
            parsed = json.loads(content)
        except ValueError:
            yield files | {name: content + " (wrong)"}
            continue
        for wrong in mutations(parsed):
            yield files | {name: json.dumps(wrong, ensure_ascii=False)}


def ungiven_run_values(answer: dict[str, Any], run_files: dict[str, str], context: str) -> list[str]:
    """The values the runs wrote into files the agent writes too that the context neither gives nor derives:
    a value the answer holds is the agent's own result; a number must stand by its key in the context; a
    formatted id is given by one of its shape (call-0001 for call-0004); a digest or a time by its rule."""
    held = {str(leaf) for leaf in leaves(answer)}
    found = []
    for name, content in run_files.items():
        try:
            value = json.loads(content)
        except ValueError:
            continue
        pairs = []

        def walk(item: Any, key: str) -> None:
            if isinstance(item, dict):
                for inner, entry in item.items():
                    walk(entry, inner)
            elif isinstance(item, list):
                for entry in item:
                    walk(entry, key)
            elif not isinstance(item, bool) and item is not None:
                pairs.append((key, item))

        walk(value, "")
        for key, leaf in pairs:
            text = str(leaf)
            if text in held or text in name:
                continue
            if isinstance(leaf, int | float):
                given = re.search(rf"{re.escape(key)}[^\n]{{1,40}}?(?<![\w.]){re.escape(text)}(?![\w.])", context) or re.search(rf"(?<![\w.]){re.escape(text)}(?![\w.])[^\n]{{1,40}}?{re.escape(key)}", context)
            elif re.fullmatch(r"[0-9a-f]{40,}", text):
                given = re.search(r"sha-?256|digest|hash", context, re.I)
            elif re.fullmatch(r"\d{4}-\d{2}-\d{2}T[\d:.]+Z?", text):
                given = re.search(r"UTC|ISO|YYYY", context)
            else:
                given = text in context or re.search(re.sub(r"\\d\+", r"\\d+", re.sub(r"\d+", r"\\d+", re.escape(text))), context)
            if not given:
                found.append(f"{key or 'a value'} = {text[:60]!r} into {name}")
    return found


def check_answer(manifest, task, arguments: dict[str, Any], answer: dict[str, Any], files: dict[str, Any], reference: dict[str, Any] | None, context: str, run_files: dict[str, str] | None = None, records: bool = False, given: str = "") -> str:
    """The proposed answer and files, beside the files the proposal's runs wrote (``run_files``): the context
    names each path and every key of a JSON file; the verifier accepts them in a fresh workspace and rejects
    a copy with one value changed. Run files that are the plugin's tool record (``records``) are the verifier's
    alone: the context need not explain them."""
    build_output(answer, task.output_type)
    if machine := sorted(leaf for leaf in leaves(answer) if isinstance(leaf, str) and re.match(r"/(Users|var|private|tmp|home|Volumes)/", leaf)):
        raise ValueError(f"the answer holds the machine path {machine[0]!r}: give paths relative to the working directory")
    # ``given``: the case's whole text (its data calls' outputs, input and input files), beside the written context.
    if not records and (unexplained := ungiven_run_values(answer, run_files or {}, f"{context}\n{given}")):
        raise ValueError(f"the runs write {unexplained[0]}, which the context never gives or derives: the agent writes that file too, so give each such value (or the rule that computes it) in the context")
    if re.search(r"\b(shown in|from|in) the (run|tool)('s)? output\b|\bthe run produced\b", context, re.I):
        raise ValueError("the context refers to a run's output, which the agent never sees: give what it holds instead")
    # A file named by the sha256 of the answer's code is a tool's record of that code: the runs make it, never the model.
    code_digests = {hashlib.sha256(text.encode("utf-8")).hexdigest() for text in leaves(answer) if isinstance(text, str) and CODE.match(text)}
    if forged := sorted(name for name in files if any(digest in name for digest in code_digests)):
        raise ValueError(f"{forged[0]} is a tool's record of the answer's code (its name is the code's sha256): make it with your runs (the tool that writes it, given the code), never in \"files\"")
    if overlap := sorted(set(files) & set(run_files or {})):
        raise ValueError(f'"files" may not rewrite what the runs wrote: {overlap}')
    files = (run_files or {}) | files
    for name, content in files.items():
        if records and name in (run_files or {}):
            continue  # the plugin's tool record: no agent writes it
        if content == DELETED:
            continue  # an input file the agent removes
        parts = Path(name).parts
        if not isinstance(content, str) or Path(name).is_absolute() or ".." in parts or not parts or name == "answer.json":
            raise ValueError(f'"files" maps relative paths (not answer.json) to their text; {name!r} is not one')
        if name not in context and name not in (run_files or {}):  # a run file's path holds its run id, which changes
            raise ValueError(f"the context does not name the file {name} the agent must write")
        try:
            missing = sorted(key for key in json_keys(json.loads(content)) if key not in context)
        except ValueError:
            missing = []
        if missing:
            raise ValueError(f"the context does not describe what goes in {name}: it never names {missing}. The file, whose every key the context must name and explain: {content[:3000]}")

    def verdict(answer: dict[str, Any], files: dict[str, str]) -> dict[str, Any]:
        with tempfile.TemporaryDirectory() as scratch:
            return verify_task(manifest, task.id, arguments, answer, reference, written(Path(scratch), answer, files))

    if not (accepted := verdict(answer, files))["valid"]:
        raise ValueError(f"the verifier rejected the proposed answer and files: {accepted['message']}")
    for wrong in mutations(answer):
        try:
            build_output(wrong, task.output_type)
        except (TypeError, ValueError):
            continue
        if not (rejected := verdict(wrong, files))["valid"]:
            return f"accepted the answer and rejected a wrong copy ({rejected['message']})"
    for wrong in file_copies(files):
        if not (rejected := verdict(answer, wrong))["valid"]:
            return f"accepted the answer and rejected a wrong copy of a file ({rejected['message']})"
    raise ValueError("the verifier accepted every wrong copy of the proposed answer and files, so it cannot tell a wrong answer here")


def workspace_files(workspace: Path) -> dict[str, str]:
    """Every file in ``workspace`` by its relative path, as text, or a binary one as a BINARY entry."""
    files = {}
    for path in sorted(workspace.rglob("*")):
        if path.is_file():
            try:
                files[path.relative_to(workspace).as_posix()] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                # A binary file (a moved photo): its bytes, which EXPECTED holds by sha256.
                files[path.relative_to(workspace).as_posix()] = BINARY + base64.b64encode(path.read_bytes()).decode()
    return files


def tool_runs(manifest, allowed: set[str], runs: list[dict[str, Any]], timeout: float, variants: bool = False) -> tuple[list[dict[str, Any]], dict[str, str]] | tuple[list[dict[str, Any]], dict[str, str], tuple | None]:
    """The outputs of ``runs``, tool calls made in order in one fresh workspace, and the files they leave
    there. They are made twice: they must give the same both times, or, with ``variants``, the second
    making is returned too (a run id or digest that differs each time: another answer as correct)."""
    made = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as scratch:
            for run in runs:
                if run["tool"] not in allowed:
                    raise ValueError(f"{run['tool']} is no tool of this task; its tools are {sorted(allowed)}")
            # The runs share one session of the plugin's server (a set-up call's run is there for the next call),
            # and a run's argument {"$from": [i, "field"]} is earlier run i's output field (a run id).
            try:
                outputs = asyncio.run(plugins.call_tools(manifest, runs, workspace=plugins.seeded(Path(scratch)), timeout=timeout, resolve=chained))
            except (RuntimeError, ValueError, TypeError) as error:
                raise ValueError(f"the runs {', '.join(run['tool'] for run in runs)} failed: {error}") from error
            inputs = plugins.CASE_FILES.get()
            outputs = relative_paths(outputs, Path(scratch))
            made.append((outputs, {name: content for name, content in workspace_files(Path(scratch)).items() if inputs.get(name) != content.encode("utf-8")}))
    if variants:
        return (*made[0], None if made[0] == made[1] else made[1])
    if made[0] != made[1]:
        raise ValueError("the runs give different outputs or files when made twice (they are nondeterministic), so nothing they write can be pinned")
    return made[0]


def swapped(value: Any, mapping: dict[str, str]) -> Any:
    """``value`` with each text of ``mapping`` replaced by its counterpart, wherever it occurs in a string."""
    if isinstance(value, str):
        for old, new in mapping.items():
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [swapped(entry, mapping) for entry in value]
    if isinstance(value, dict):
        return {swapped(key, mapping): swapped(entry, mapping) for key, entry in value.items()}
    return value


def relative_paths(value: Any, workspace: Path) -> Any:
    """``value`` with every path inside ``workspace`` written relative to it: a run's absolute path names the
    making's own folder, never the agent's."""
    text = json.dumps(value, ensure_ascii=False)
    for prefix in sorted({str(workspace), str(workspace.resolve())}, key=len, reverse=True):
        text = text.replace(json.dumps(prefix + "/")[1:-1], "").replace(json.dumps(prefix)[1:-1], ".")
    return json.loads(text)


def exact_code(manifest, task, arguments, reference, expected: dict[str, Any], extra: dict[str, Any], files: dict[str, str], code: list[str]) -> bool:
    """Whether the student's verifier holds the code to its exact text: it rejects the code with one insignificant
    change (a space before its first comma, else a final newline). Then only one text is correct, exact equality
    matches the student, and the skill states the rules that build it."""
    changed = {text: text.replace(",", " ,", 1) if "," in text else text + "\n" for text in code}
    answer, own = readdressed(expected, swapped(expected, changed), files)
    return not plugin_accepts(manifest, task, arguments, reference, answer | extra, own, mutated=True)


def readdressed(expected: dict[str, Any], answer: dict[str, Any], files: dict[str, str]) -> tuple[dict[str, Any], dict[str, str]]:
    """Another answer with its files kept consistent, as the agent would write them: a text of EXPECTED the answer
    changes (other code) is changed in the files too, the sha256 of a changed text swapped for the new text's,
    and a file named by the sha256 of its content renamed, with that digest swapped wherever the answer holds it."""
    changed = {expected[key]: answer[key] for key in expected if isinstance(expected[key], str) and isinstance(answer.get(key), str) and answer[key] != expected[key]}
    escaped = {json.dumps(old, ensure_ascii=False)[1:-1]: json.dumps(new, ensure_ascii=False)[1:-1] for old, new in changed.items()}
    files = {name: swapped(content, escaped) if not content.startswith(BINARY) else content for name, content in files.items()}
    # A digest of a changed text (a record named by the sha256 of the code) is that of the new text.
    digests = {hashlib.sha256(old.encode("utf-8")).hexdigest(): hashlib.sha256(new.encode("utf-8")).hexdigest() for old, new in changed.items()}
    files = {name: swapped(content, digests) if not content.startswith(BINARY) else content for name, content in files.items()}
    for name, content in files.items():
        for token in re.findall(r"\b[0-9a-f]{64}\b", name):
            digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
            if digest != token and not content.startswith(BINARY):
                digests[token] = digest
    return swapped(answer, digests), {swapped(name, digests): content for name, content in files.items()}


def variant_answer(answer: dict[str, Any], files: dict[str, str], run_files: dict[str, str], first: list[Any], second: tuple) -> tuple[dict[str, Any], dict[str, str]]:
    """The answer and files for the runs' second making: each text the runs gave differently (a run id, a
    digest) swapped for its second value, the second making's files in place of the first's."""
    one, two = [leaf for leaf in json_leaves(first)], [leaf for leaf in json_leaves(second[0])]
    if len(one) != len(two):
        raise ValueError("the runs' two makings give outputs of different shapes, so no second answer can be derived")
    mapping = {str(a): str(b) for a, b in zip(one, two) if a != b and isinstance(a, str) and isinstance(b, str)}
    return swapped(answer, mapping), second[1] | swapped({name: content for name, content in files.items() if name not in run_files}, mapping)


def volatile_texts(first: list[Any], second: list[Any]) -> set[str]:
    """The texts the runs' two makings give differently (a run id, a digest, a path holding them)."""
    return {str(a) for a, b in zip(json_leaves(first), json_leaves(second)) if a != b and isinstance(a, str)}


def json_leaves(value: Any) -> list[Any]:
    """The leaves of a JSON value in document order."""
    if isinstance(value, dict):
        return [leaf for entry in value.values() for leaf in json_leaves(entry)]
    if isinstance(value, list):
        return [leaf for entry in value for leaf in json_leaves(entry)]
    return [value]


def reference_files(manifest, task, tool: str, arguments: dict[str, Any], reference: dict[str, Any], timeout: float) -> dict[str, str]:
    """The files the reference leaves in its workspace, for a student's verifier that reads them; its output
    must be ``reference`` again."""
    outputs, files = tool_runs(manifest, {tool}, [{"tool": tool, "arguments": arguments}], timeout)
    if outputs[0] != reference:
        raise ValueError(f"{tool} gives another output on another call (it is nondeterministic), so its answer cannot be pinned")
    return files


def answered(manifest, task, tool: str) -> bool:
    """Whether the reference's output holds the task's output: each task output field, as its schema."""
    given = output_schema(manifest.tool(tool).output_type)["properties"]
    return all(given.get(name) == schema for name, schema in output_schema(task.output_type)["properties"].items())


def data_tools(task) -> list[str]:
    """The task's data tools: its tools, other than its reference, that DATA_TOOLS names."""
    return [tool for tool in task.tools if tool != task.reference and any(tool.startswith(name) if name.endswith("_") else tool == name for name in DATA_TOOLS)]


def traced(manifest, task, tool: str, arguments: dict[str, Any], timeout: float, pure: bool) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A call made as the reference is pinned, and what it read (tracer/sitecustomize.py); with ``pure``,
    a call that leaves a file in its workspace is rejected."""
    with tempfile.TemporaryDirectory() as scratch:
        workspace, trace = Path(scratch) / "workspace", Path(scratch) / "trace" / "reads.jsonl"
        workspace.mkdir()
        if tool != plugins.INPUTS_BY.get():
            plugins.seeded(workspace)
        trace.parent.mkdir()
        trace.touch()
        try:
            # A data call's own reads are traced too, so the reference's reads it covers count.
            traced_tools = sorted(set(data_tools(task)) | ({tool} if pure else set()))
            output = asyncio.run(plugins.call_tool(manifest, tool, arguments, workspace=workspace, timeout=timeout, trace=(trace, traced_tools)))
        except (RuntimeError, ValueError) as error:
            raise RuntimeError(f"{tool} could not answer {json.dumps(arguments)}: {error}") from error
        left = sorted(
            str(path.relative_to(workspace)) for path in workspace.rglob("*")
            if path.is_file() and path.relative_to(workspace).as_posix() not in plugins.CASE_FILES.get() and not path.relative_to(workspace).parts[0].startswith(".") and not any(re.fullmatch(r"[0-9a-f]{12,}", part) for part in path.relative_to(workspace).parts[:-1])
        )
        if pure and left:
            raise ValueError(f"{tool} left files in its workspace ({', '.join(left[:5])}), so it is no pure read: a call that writes the files the task works on (a seeded generator, or a read that writes its own cache) goes in \"inputs\", not \"calls\"; a call that starts a run is no data call: use the reads that work without a run (such as a search with an empty run id)")
        reads = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
    for read in reads:
        if "untraceable" in read:
            raise Untraceable(read["untraceable"])
    return output, reads


def chained(arguments: Any, earlier: list[dict[str, Any]]) -> Any:
    """``arguments`` with each {"$from": [i, "field", ...]} replaced by that field of earlier call i's output."""
    if isinstance(arguments, dict) and set(arguments) == {"$from"}:
        index, *path = arguments["$from"]
        if not isinstance(index, int) or not 0 <= index < len(earlier):
            raise ValueError(f'{{"$from": {arguments["$from"]}}} names no earlier call')
        value = earlier[index]
        for key in path:
            if not isinstance(value, dict | list) or (isinstance(value, dict) and key not in value):
                raise ValueError(f'{{"$from": {arguments["$from"]}}}: the output has no {key!r}')
            value = value[key]
        return value
    if isinstance(arguments, str) and arguments.startswith("$from"):
        raise ValueError(f'{arguments!r} is no chained argument: write {{"$from": [<call index>, "<field>"]}}, an object')
    if isinstance(arguments, dict):
        return {key: chained(value, earlier) for key, value in arguments.items()}
    if isinstance(arguments, list):
        return [chained(value, earlier) for value in arguments]
    return arguments


def data_session(manifest, task, calls: list[dict[str, Any]], timeout: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[list[dict[str, Any]]]]:
    """The model's data calls made in order in ONE session of the plugin's server (a connection or run a call
    opens is there for the next; {"$from": [i, "field"]} is earlier call i's output field), traced: the calls
    with their arguments resolved, their outputs, and what each read. Each is any tool of the plugin but the
    reference; together they must leave no file (but a hidden log or run-id byproducts) and give the same
    outputs when made again."""
    tools = {tool.name for tool in manifest.tools}
    for call in calls:
        if call["tool"] not in tools or call["tool"] == task.reference:
            raise ValueError(f"{call['tool']} is no tool of the plugin that a data call may name (its tools, but the reference: {sorted(tools - {task.reference})})")
    made = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as scratch:
            workspace, trace = Path(scratch) / "workspace", Path(scratch) / "trace" / "reads.jsonl"
            workspace.mkdir()
            plugins.seeded(workspace)
            trace.parent.mkdir()
            trace.touch()
            resolved, reads, seen = [], [], [0]

            def split(call: dict[str, Any], arguments: dict[str, Any]) -> None:
                lines = trace.read_text(encoding="utf-8").splitlines()
                reads.append([json.loads(line) for line in lines[seen[0]:]])
                seen[0] = len(lines)
                resolved.append({"tool": call["tool"], "arguments": arguments})

            traced_tools = sorted(set(data_tools(task)) | {call["tool"] for call in calls})
            try:
                outputs = asyncio.run(plugins.call_tools(manifest, calls, workspace=workspace, timeout=timeout, resolve=chained, trace=(trace, traced_tools), after=split))
            except (RuntimeError, ValueError, TypeError) as error:
                raise ValueError(f"the calls {', '.join(call['tool'] for call in calls)} failed: {error}") from error
            left = sorted(
                str(path.relative_to(workspace)) for path in workspace.rglob("*")
                if path.is_file() and path.relative_to(workspace).as_posix() not in plugins.CASE_FILES.get() and not path.relative_to(workspace).parts[0].startswith(".")
                and not any(re.fullmatch(r"[0-9a-f]{12,}", part) for part in path.relative_to(workspace).parts[:-1])
                and not under_inputs(path.relative_to(workspace).as_posix())  # its own ledger beside the input tree
            )
            if left:
                raise ValueError(f"the calls left files in their workspace ({', '.join(left[:5])}), so they are no pure reads: a call that writes the files the task works on goes in \"inputs\"")
            for read in (read for call_reads in reads for read in call_reads):
                if "untraceable" in read:
                    raise Untraceable(read["untraceable"])
            # What the calls log in a hidden folder (.ledger/calls.jsonl) a student's verifier may read, and no agent
            # can make: it ships as the case's input file, as the first making left it.
            hidden = {
                path.relative_to(workspace).as_posix(): path.read_bytes() for path in workspace.rglob("*")
                if path.is_file() and path.relative_to(workspace).parts[0].startswith(".") and path.relative_to(workspace).as_posix() not in plugins.CASE_FILES.get()
            }
            made.append((resolved, outputs, reads, hidden))
    if made[0][1] != made[1][1]:
        raise ValueError("the calls give other outputs when made again, so they are no pure reads: a call that starts a run (a fresh run id) is no data call; use the reads that work without a run")
    plugins.CASE_FILES.set(plugins.CASE_FILES.get() | made[0][3])
    return made[0][:3]


def reference_writes(manifest, tool: str, arguments: dict[str, Any], timeout: float) -> bool:
    """Whether the reference, called on the case's input in a fresh workspace, leaves files there (besides a hidden
    folder): it makes the tree the task works on."""
    with tempfile.TemporaryDirectory() as scratch:
        try:
            asyncio.run(plugins.call_tool(manifest, tool, arguments, workspace=Path(scratch), timeout=timeout))
        except (RuntimeError, ValueError, TypeError):
            return False  # it cannot answer this input: the proposal's own checks say why
        return any(path.is_file() and not path.relative_to(scratch).parts[0].startswith(".") for path in Path(scratch).rglob("*"))


def writes_files(manifest, task, calls: list[dict[str, Any]], timeout: float) -> bool:
    """Whether data calls leave files the task works on in their workspace (they are inputs, not pure reads)."""
    try:
        data_session(manifest, task, calls, timeout)
    except ValueError as error:
        return str(error).startswith("the calls left files")
    return False


def data_call(manifest, task, call: dict[str, Any], timeout: float) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """The output of one call the model named, and what it read: a call to any tool of the plugin but the
    task's reference that is a pure read (it leaves no file in its workspace, and gives the same output when
    made again)."""
    tools = {tool.name for tool in manifest.tools}
    if call["tool"] not in tools or call["tool"] == task.reference:
        raise ValueError(f"{call['tool']} is no tool of the plugin that a data call may name (its tools, but the reference: {sorted(tools - {task.reference})})")
    build_output(call["arguments"], manifest.tool(call["tool"]).input_type)
    output, reads = traced(manifest, task, call["tool"], call["arguments"], timeout, pure=True)
    if traced(manifest, task, call["tool"], call["arguments"], timeout, pure=True)[0] != output:
        raise ValueError(f"{call_key(call)} gives another output when made again, so it is no pure read: a call that starts a run (a fresh run id) is no data call; use the tools' reads that work without a run (such as a search with an empty run id)")
    return output, reads


def call_key(call: dict[str, Any]) -> str:
    return f"{call['tool']} {json.dumps(call['arguments'], ensure_ascii=False, sort_keys=True)}"


def call_text(calls: list[dict[str, Any]], outputs: dict[str, dict[str, Any]]) -> list[str]:
    """Each call as `<tool> <arguments>:` and its verbatim output on the next line."""
    return [f"{call_key(call)}:\n{json.dumps(outputs[call_key(call)], ensure_ascii=False)}" for call in calls]


def leaves(value: Any) -> set[Any]:
    """The strings and numbers in ``value`` (a whole float as an int), not its keys."""
    if isinstance(value, dict):
        return set().union(*map(leaves, value.values()))
    if isinstance(value, list):
        return set().union(*map(leaves, value))
    if isinstance(value, bool) or value is None:
        return set()
    return {int(value) if isinstance(value, float) and value.is_integer() else value}


def enums(schema: Any) -> set[Any]:
    """Every value an `enum` of a JSON Schema allows."""
    if isinstance(schema, dict):
        return set(schema.get("enum", [])).union(*map(enums, schema.values()))
    if isinstance(schema, list):
        return set().union(*map(enums, schema))
    return set()


def evidence(text: str, tokens: set[str]) -> bool:
    """Whether a string of the answer can show data the plugin holds: not a single character, and not made
    only of words of the task's input."""
    return len(text) > 1 and not set(TOKEN.findall(text)) <= tokens


def under_inputs(text: str) -> bool:
    """Whether ``text`` is a workspace path under a folder the case's input files make (file-organizer/1-small.ids.json
    beside the input tree file-organizer/1-small/): path arithmetic on the given tree, no data of its own."""
    tops = {name.split("/")[0] for name in plugins.CASE_FILES.get() if "/" in name}
    return bool(re.fullmatch(r"[\w.-]+(/[\w.-]+)+", text)) and text.split("/")[0] in tops


def digests_of(text: str, digests: set[str]) -> bool:
    """Whether ``text`` is only digests of the case's input files, joined by separators."""
    tokens = re.findall(r"[0-9a-f]{64}", text)
    return bool(tokens) and all(token in digests for token in tokens) and not re.sub(r"[0-9a-f]{64}", "", text).strip(":;, -|")


def not_covered(
    manifest, task, tool: str, arguments: dict[str, Any], context: str, calls: list[dict[str, Any]], outputs: dict, reads: dict, timeout: float, files: set[str] | None = None
) -> str | None:
    """What the reference reads, or answers, that the case's data does not cover, or None. Raises Untraceable.

    Each read the reference's call makes must be one a data call made too, or, for a function call, have
    every string of its arguments in what the agent is shown (in the context, input, calls or outputs);
    numbers are taken as worked out. And every string of its answer (the task's output fields) that is
    evidence of plugin data (see evidence(); not an enum value of the output schema) and that the plugin
    stores in a data file (a file under src/ other than code) must be in the case's data (its input, call
    arguments and outputs): that catches data the reference reads from a loaded object without a call.
    With ``files``, each plugin data file the reference opens that no data call opens is added to it (the
    task's reference data, which the skill gives verbatim) instead of counted as missing."""
    answer, reference = traced(manifest, task, tool, arguments, timeout, pure=False)
    made = {(read["read"], read["arguments"]) for call in calls for read in reads[call_key(call)]}
    known = leaves(arguments).union(*(leaves(call["arguments"]) | leaves(outputs[call_key(call)]) for call in calls))
    # The case's inputs are in the agent's workspace: what they hold is shown too.
    inputs = [*plugins.CASE_FILES.get(), *(content.decode("utf-8", "replace") for content in plugins.CASE_FILES.get().values())]
    shown = "\n".join([context, "<workspace>", json.dumps(arguments, ensure_ascii=False), *call_text(calls, outputs), *inputs])
    # Each text of the case's data as written too (call_text escapes a quote inside it).
    shown += "\n" + "\n".join(str(leaf) for leaf in known if isinstance(leaf, str))
    # The sha256 of an input file's content is the agent's to compute (sha256_text of its text).
    digests = {hashlib.sha256(content).hexdigest() for content in plugins.CASE_FILES.get().values()}
    unmade = [read for read in reference if (read["read"], read["arguments"]) not in made]
    if files is not None:
        files.update(read["read"].removeprefix("file ") for read in unmade if read["values"] is None and read["read"].startswith("file "))
        unmade = [read for read in unmade if not (read["values"] is None and read["read"].startswith("file "))]
    missing = [
        # The very strings the case leaves out, not a cut dump of every value (the cut may hide them).
        f"{read['read']} needs {sorted(leaf[:120] for leaf in leaves(read['values']) if isinstance(leaf, str) and leaf not in shown and not digests_of(leaf, digests) and not under_inputs(leaf))}"
        if read["values"] is not None else read["read"]
        for read in unmade
        if read["values"] is None or not all(leaf in shown or digests_of(leaf, digests) or under_inputs(leaf) for leaf in leaves(read["values"]) if isinstance(leaf, str))
    ]
    schema = output_schema(task.output_type)
    tokens = {token for leaf in leaves(arguments) if isinstance(leaf, str) for token in TOKEN.findall(leaf)}
    strings = {
        leaf for key, value in answer.items() if key in schema["properties"] for leaf in leaves(value) if isinstance(leaf, str) and evidence(leaf, tokens)
    } - known - enums(schema)
    if strings:
        data_files = [path for path in (manifest.root / "src").rglob("*") if path.is_file() and path.suffix not in {".py", ".pyc"}]
        stored = "\n".join((gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()).decode("utf-8", "replace") for path in data_files)
        given = "\n".join([*((manifest.root / name).read_text(encoding="utf-8") for name in sorted(files or set())), *inputs])
        missing += [f"the answer's {json.dumps(leaf, ensure_ascii=False)[:80]}, which a plugin data file holds" for leaf in sorted(strings) if leaf in stored and leaf not in given]
    return f"{len(missing)} things the reference uses that the case's data does not give: {'; '.join(missing[:8])}" if missing else None


def reference_text(root: Path, names: set[str]) -> str:
    """The reference data section of a case's context: each plugin data file by its path, then its content."""
    if not names:
        return ""
    parts = []
    for name in sorted(names):
        path = root / name
        try:
            parts.append(f"=== {name} ===\n{path.read_text(encoding='utf-8').strip()}")
        except UnicodeDecodeError as error:
            raise ValueError(f"the reference reads {name}, which is not text, so no skill can give it") from error
    text = "\n\n".join(parts)
    if len(text) > REFERENCE_CHARS:
        return resource_text(root, names)
    return f"{REFERENCE_HEADING}\n\n{text}"


def resource_text(root: Path, names: Sequence[str]) -> str:
    """The resource section of a case's context: each plugin file the task ships in its skill folder, which
    must be a file of the plugin's source, of at most RESOURCE_BYTES, that exports (resource_file)."""
    for name in names:
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            raise ValueError(f"the resource {name} is no file of the plugin")
        if path.stat().st_size > RESOURCE_BYTES:
            raise ValueError(f"the resource {name} is {path.stat().st_size} bytes, over the {RESOURCE_BYTES} a resource file may hold")
        resource_file(root, name)
    return "\n".join([RESOURCE_HEADING, *sorted(names)])


def resource_file(root: Path, name: str) -> tuple[str, str]:
    """A resource's file name in the skill folder and its content: the plugin file verbatim, or for a Python
    module its module-level literal constants as one JSON object (read with ast.literal_eval, never run)."""
    path = root / name
    if path.suffix != ".py":
        try:
            return path.name, path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            raise ValueError(f"the resource {name} is not text") from error
    constants = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) and node.value is not None else []
        for target in targets:
            if isinstance(target, ast.Name):
                try:
                    constants[target.id] = ast.literal_eval(node.value)
                except ValueError:
                    continue
    if not constants:
        raise ValueError(f"the resource {name} is a Python module with no literal constants to export")
    return f"{path.stem}.json", json.dumps(constants, ensure_ascii=False, default=list)


def case_inputs(manifest, root: Path, spec: list[dict[str, Any]], timeout: float) -> dict[str, bytes]:
    """The files a case's workspace starts with: each call of ``spec`` made in order in one fresh workspace
    (any tool of the plugin; made twice, it must write the same bytes and modification times), and each
    plugin file copied to its path. Their modification times are set as CASE_TIMES."""
    made = []
    for _ in range(2):
        started = time.time()
        with tempfile.TemporaryDirectory() as scratch:
            for entry in spec:
                if set(entry) in ({"file"}, {"file", "to"}) and isinstance(entry["file"], str) and isinstance(entry.get("to", entry["file"]), str):
                    source = (root / entry["file"]).resolve()
                    if not source.is_relative_to(root.resolve()) or not source.is_file() or source.stat().st_size > RESOURCE_BYTES:
                        raise ValueError(f"the input {entry['file']} is no plugin file of at most {RESOURCE_BYTES} bytes")
                    # Copied to its own path, or to "to" (the workspace path the task reads it from).
                    target = Path(scratch) / entry.get("to", entry["file"])
                    if not target.resolve().is_relative_to(Path(scratch).resolve()):
                        raise ValueError(f"the input's path {entry['to']!r} is outside the workspace")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                elif set(entry) == {"tool", "arguments"} and isinstance(entry["arguments"], dict):
                    if entry["tool"] not in {tool.name for tool in manifest.tools}:
                        raise ValueError(f"{entry['tool']} is no tool of the plugin")
                    try:
                        asyncio.run(plugins.call_tool(manifest, entry["tool"], entry["arguments"], workspace=Path(scratch), timeout=timeout))
                    except (RuntimeError, ValueError, TypeError) as error:
                        raise ValueError(f"the input call {call_key(entry)} failed: {error}") from error
                else:
                    raise ValueError('each input is {"tool": <a tool>, "arguments": {...}} or {"file": <a plugin file>} (with "to": <its path in the workspace> to copy it elsewhere)')
            # A virtual environment (a folder holding pyvenv.cfg), byte code and a .git folder are built, never inputs.
            venvs = [path.parent for path in Path(scratch).rglob("pyvenv.cfg")]
            found = sorted(
                path for path in Path(scratch).rglob("*")
                if path.is_file() and "__pycache__" not in path.parts and ".git" not in path.parts and not any(path.is_relative_to(venv) for venv in venvs)
            )
            # A modification time counts only when it was set (older than this making): a file written now has none to keep.
            made.append((
                {path.relative_to(scratch).as_posix(): path.read_bytes() for path in found},
                {path.relative_to(scratch).as_posix(): path.stat().st_mtime for path in found if path.stat().st_mtime < started - 1},
            ))
    differ = sorted(name for name in set(made[0][0]) | set(made[1][0]) if made[0][0].get(name) != made[1][0].get(name) or made[0][1].get(name) != made[1][1].get(name))
    # A tool's own record in a hidden folder (.judge/ready.json, with its time) may differ: every workspace is
    # seeded with the first making's bytes, so the case is pinned on them alike.
    differ = [name for name in differ if not any(part.startswith(".") for part in Path(name).parts[:-1]) or name not in made[0][0] or name not in made[1][0]]
    if differ:
        raise ValueError(f"the inputs differ when made twice (their bytes or set modification times: {differ[:8]}), so no case can be pinned on them")
    if not made[0][0]:
        raise ValueError("the inputs leave no file in the workspace")
    plugins.CASE_TIMES.set(made[0][1])
    # A uv project among the inputs is the case's prepared environment: its packages fetched into the cache now.
    projects = sorted({str(Path(name).parent) for name in made[0][0] if Path(name).name == "uv.lock" and str(Path(name).parent / "pyproject.toml").removeprefix("./") in made[0][0]})
    if len(projects) > 1:
        raise ValueError(f"the inputs hold {len(projects)} uv projects ({projects}); a case has at most one prepared environment")
    plugins.CASE_ENV.set(projects[0] if projects else None)
    if projects:
        with tempfile.TemporaryDirectory() as scratch:
            for name, content in made[0][0].items():
                if name.startswith(f"{projects[0]}/") or projects[0] == ".":
                    (Path(scratch) / name).parent.mkdir(parents=True, exist_ok=True)
                    (Path(scratch) / name).write_bytes(content)
            plugins.env_sync(Path(scratch) / projects[0], offline=False)
    return made[0][0]


def inputs_spec(context: str) -> list[dict[str, Any]]:
    """The inputs a case's context names (INPUTS_HEADING), or none."""
    head = context.split(DATA_HEADING, 1)[0]
    return json.loads(head.split(INPUTS_HEADING, 1)[1].strip().splitlines()[0]) if INPUTS_HEADING in head else []


def context_parts(context: str) -> tuple[str, str, list[str]]:
    """A case's context as its rules (before any reference data, resources, inputs and data calls), its
    reference data and its resource files."""
    head = context.split(DATA_HEADING, 1)[0].split(INPUTS_HEADING, 1)[0]
    head, _, resources = head.partition(RESOURCE_HEADING)
    rules, _, data = head.partition(REFERENCE_HEADING)
    return rules.strip(), data.strip(), [line.strip() for line in resources.strip().splitlines() if line.strip()]


def stored_calls(context: str) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """The data calls a case's context ends with, and their outputs."""
    calls, outputs = [], {}
    for entry in context.split(DATA_HEADING, 1)[1].strip().split("\n\n") if DATA_HEADING in context else []:
        head, output = entry.split(":\n", 1)
        tool, arguments = head.split(" ", 1)
        calls.append({"tool": tool, "arguments": json.loads(arguments)})
        outputs[call_key(calls[-1])] = json.loads(output)
    return calls, outputs


def tools_needed(manifest, task, tool: str, arguments: dict[str, Any], timeout: float) -> str | None:
    """Pin ``tool``'s answer and verify it, kept to the task's output fields, in a fresh, empty workspace:
    None when the verifier accepts it, UNCHECKABLE when it is no task output, else why the task needs the plugin's tools."""
    reference, _ = asyncio.run(pin(manifest, tool, arguments, None, timeout))
    fields = output_schema(task.output_type)["properties"]
    answer = {key: value for key, value in reference.items() if key in fields}
    try:
        build_output(answer, task.output_type)
    except (TypeError, ValueError):
        return UNCHECKABLE
    with tempfile.TemporaryDirectory() as scratch:
        verdict = verify_task(manifest, task.id, arguments, answer, reference, plugins.seeded(Path(scratch)))
    return None if verdict["valid"] else NEEDS_TOOLS + verdict["message"]


def served_reference(manifest, task, timeout: float) -> str | None:
    """The task's reference tool, or None when the plugin's server does not serve it as declared: then the
    case is made as for a task without one, the student's verifier judging the answer by itself."""
    tool = reference_tool(task)
    if tool is None:
        return None
    if plugins.task_interface(manifest.root / "verifier") in ("older", "traced") and not plugins.reads_reference(manifest.root / "verifier"):
        # An older verifier that judges the agent's files alone, never reading the reference: none is pinned.
        print(f"{manifest.id}: its verifier judges the agent's files and never reads the reference: made as a task without one", flush=True)
        return None
    with tempfile.TemporaryDirectory() as scratch:
        served = asyncio.run(plugins.served_tools(manifest, workspace=Path(scratch), timeout=timeout))
    if tool not in served:
        print(f"{manifest.id}: its server does not serve its reference {tool}: made as a task without a reference", flush=True)
        return None
    return tool


def check_existing(config: MakeCasesConfig, cases: Cases) -> str | None:
    """The first verdict of an existing cases file's cases to answer that is not None, else None."""
    with plugins.prepared_plugin(cases.plugin, config.sync_timeout) as folder:
        manifest = plugins.load_manifest(folder)
        task = manifest.task(cases.task)
        tool = reference_tool(task)
        for arguments in cases.answer if tool is not None else []:
            if (needs := tools_needed(manifest, task, tool, arguments, config.timeout)) not in (None, UNCHECKABLE):
                return needs
        calls, stored = stored_calls(cases.context or "")
        outputs, reads = {}, {}
        try:
            for call in calls:
                outputs[call_key(call)], reads[call_key(call)] = data_call(manifest, task, call, config.timeout)
                if outputs[call_key(call)] != stored[call_key(call)]:
                    return f"{NOT_COVERED}{call_key(call)} now gives another output than the case holds"
            for arguments in cases.answer if tool is not None and calls else []:
                if (missing := not_covered(manifest, task, tool, arguments, cases.context, calls, outputs, reads, config.timeout)) is not None:
                    return NOT_COVERED + missing
        except Untraceable as why:
            return f"{NOT_COVERED}its reads cannot be traced: {why}"
        except (ValueError, RuntimeError) as failure:
            return f"{NOT_COVERED}{failure}"
        return None


def make_case(config: MakeCasesConfig, client: OpenAI, spend: Spend, plugin: str, version: str, task_id: str, ready: Path | None = None) -> dict[str, Any]:
    """Propose and check one task's case; write its cases file, with the case kept or the bug."""
    record: dict[str, Any] = {"plugin": plugin, "task": task_id, "attempts": 0}
    path = cases_file(plugin)
    try:
        with nullcontext(ready) if ready is not None else plugins.prepared_plugin(plugin, config.sync_timeout) as folder:
            manifest = plugins.load_manifest(folder)
            task = manifest.task(task_id)
            tool = served_reference(manifest, task, config.timeout)
            answering = {"context", "input", "calls", "answer", "files", "runs", "resources", "inputs"}
            if tool is None:
                keys, pinning = answering, f"{config.unpinned}\n{config.answer_files}"
            elif answered(manifest, task, tool):
                keys, pinning = {"context", "input", "calls", "resources", "inputs"}, config.pinned_by.format(tool=tool, description=manifest.tool(tool).description)
            else:
                pinned = config.pinned_by.format(tool=tool, description=manifest.tool(tool).description)
                keys, pinning = answering, f"{pinned}\n{config.unanswered}\n{config.answer_files}"
            tools = "\n".join(
                f"- {name}: {manifest.tool(name).description}\n  input JSON Schema: {json.dumps(manifest.tool(name).input)}" for name in data_tools(task)
            )
            messages = [
                {"role": "system", "content": config.system_prompt.format(today=subprocess.check_output(["date", "-u", "+%Y-%m-%d"], text=True).strip())},
                {
                    "role": "user",
                    "content": config.prompt.format(
                        plugin=plugin,
                        task=task.id,
                        description=task.description,
                        instructions=task.instructions,
                        input_schema=json.dumps(output_schema(task.input_type), indent=2),
                        output_schema=json.dumps(output_schema(task.output_type), indent=2),
                        runner=task.runner,
                        pinning=pinning,
                        data_tools=tools or "(none: calls must be empty)",
                        source=source_text(folder, config),
                    ) + ("" if not manifest.hosts else LIVE_NOTE.format(hosts=", ".join(sorted(manifest.hosts)))),
                },
            ]
            error, errors, outputs, reads, seen, run_files, run_outputs, variant, shown_inputs = None, [], {}, {}, None, {}, [], None, None
            # Only rejected proposals count against attempts; a turn that shows the model its calls' outputs does not.
            for attempt in range(1, 3 * config.attempts + 1):
                if len(errors) >= config.attempts:
                    break
                record["attempts"] = attempt
                extra = {} if config.reasoning_effort is None else {"reasoning": {"effort": config.reasoning_effort}}
                reply = client.chat.completions.create(model=config.model, messages=messages, max_tokens=config.max_tokens, extra_body=extra)
                spend.add(reply.usage)
                choice = reply.choices[0]
                text = choice.message.content or ""
                messages.append({"role": "assistant", "content": text})
                try:
                    if not text.strip():
                        raise ValueError(f"the reply was empty (finish reason {choice.finish_reason}): think less, then reply")
                    value = proposal(text, keys)
                    arguments, context = value["input"], value["context"]
                    # The case's inputs, made by code, seed every workspace of this proposal from here on.
                    plugins.CASE_TIMES.set({})
                    plugins.CASE_ENV.set(None)
                    generated = any(entry.get("tool") not in (None, tool) and entry.get("arguments") == arguments for entry in value["inputs"])
                    if tool is not None and generated and reference_writes(manifest, tool, arguments, config.timeout):
                        # The inputs are generated from the case's input by another tool, and the reference itself makes
                        # that tree (its tree is the agent's start): the inputs are the reference call, by code.
                        value["inputs"] = [entry for entry in value["inputs"] if "file" in entry] + [{"tool": tool, "arguments": arguments}]
                    # This proposal's inputs first, so whether its calls write files is judged on its own workspace.
                    plugins.CASE_FILES.set(case_inputs(manifest, folder, value["inputs"], config.timeout) if value["inputs"] else {})
                    # Inputs made by the reference itself (its tree is the agent's start): it runs in a fresh workspace.
                    plugins.INPUTS_BY.set(task.reference if any(entry.get("tool") == task.reference for entry in value["inputs"]) else None)
                    if value["calls"] and "$from" not in json.dumps(value["calls"]) and writes_files(manifest, task, value["calls"], config.timeout):
                        # Calls that write the files the task works on are inputs, moved there by code (made twice, they
                        # must write the same bytes): the agent reads the files, which the context must name.
                        value["inputs"], value["calls"] = [*value["inputs"], *value["calls"]], []
                        plugins.CASE_FILES.set(case_inputs(manifest, folder, value["inputs"], config.timeout))
                    if "files" in value:
                        value["files"] = proposed_files(value["files"])  # copies of input files and removed ones resolved
                    if value["inputs"] and json.dumps(value["inputs"], sort_keys=True) != shown_inputs:
                        # The inputs' real paths, shown once, so the calls and the context name them exactly.
                        shown_inputs = json.dumps(value["inputs"], sort_keys=True)
                        made_paths = {name: f"{len(content)} bytes, sha256 {hashlib.sha256(content).hexdigest()}" for name, content in plugins.CASE_FILES.get().items()}
                        messages.append({"role": "user", "content": f"Your inputs wrote these files: {json.dumps(made_paths)}\n\nPropose again, the same JSON object, naming these exact paths."})
                        error = f"proposal {attempt} named inputs the model had not seen"
                        continue
                    build_output(arguments, task.input_type)
                    # Calls may chain: an argument {"$from": [i, "field"]} is earlier call i's output field.
                    # The data calls run together, in order, in one session of the plugin's server.
                    new, made = [], []
                    if value["calls"]:
                        resolved, session_outputs, session_reads = data_session(manifest, task, value["calls"], config.timeout)
                        for call, output, call_reads in zip(resolved, session_outputs, session_reads):
                            if call_key(call) not in outputs:
                                new.append(call)
                            outputs[call_key(call)], reads[call_key(call)] = output, call_reads
                            made.append(call)
                    value["calls"] = made
                    if new:
                        shown = "\n\n".join(call_text(new, outputs))
                        print(f"{plugin} · {task_id}: proposal {attempt} made {len(new)} data calls", flush=True)
                        messages.append({"role": "user", "content": f"The outputs of your new calls:\n{shown}\n\n{config.data_shown}"})
                        error = f"proposal {attempt} named data calls the model had not seen"
                        continue
                    if "runs" in keys and value["runs"] and json.dumps(value["runs"], sort_keys=True) != seen:
                        run_outputs, run_files, variant = tool_runs(manifest, set(task.tools), value["runs"], config.timeout, variants=True)
                        seen = json.dumps(value["runs"], sort_keys=True)
                        shown = json.dumps({"outputs": run_outputs, "files": run_files}, ensure_ascii=False)[:20000]
                        if variant is not None:
                            shown += "\n\nMade a second time they give other values (such as a run id or a digest): answer from the first making above; the second is taken as another correct answer."
                        messages.append({"role": "user", "content": f"Your runs, made in order in a fresh workspace, gave these outputs and left these files:\n{shown}\n\nPropose again, the same JSON object, now that you have seen them."})
                        error = f"proposal {attempt} named runs the model had not seen"
                        continue
                    general: set[str] = set()
                    # A live case (the plugin reaches the network; no data calls, no inputs): the agent fetches what the
                    # reference reads itself, so no read of it is data the case must give.
                    live = bool(manifest.hosts) and not value["calls"] and not value["inputs"]
                    if tool is not None and not live and (missing := not_covered(manifest, task, tool, arguments, context, value["calls"], outputs, reads, config.timeout, general)):
                        raise ValueError(NOT_COVERED + missing + ". Add the data calls that give these")
                    written_context = context
                    if general:
                        context = "\n\n".join([context, reference_text(folder, general)])
                    if value["inputs"]:
                        context = "\n\n".join([context, INPUTS_HEADING, json.dumps(value["inputs"], ensure_ascii=False)])
                    if value["resources"]:
                        if RESOURCE_HEADING in context:
                            raise ValueError("the reference's data files are resources already: name no other")
                        context = "\n\n".join([context, resource_text(folder, value["resources"])])
                    if value["calls"]:
                        context = "\n\n".join([context, DATA_HEADING, *call_text(value["calls"], outputs)])
                    if "answer" in keys:
                        reference = None if tool is None else asyncio.run(pin(manifest, tool, arguments, None, config.timeout))[0]
                        answer, files, runs = value["answer"], value["files"], {}
                        if value["runs"]:
                            # The runs made again after the reference is pinned (a student's verifier may require its
                            # files saved after that), the answer moved onto their values (a run id, a digest).
                            outputs_now, runs, variant = tool_runs(manifest, set(task.tools), value["runs"], config.timeout, variants=True)
                            answer, moved = variant_answer(answer, files, run_files, run_outputs, (outputs_now, runs))
                            files = {name: content for name, content in moved.items() if name not in runs}
                            # When the last run's output is a whole answer (a save tool's receipt summary), code takes it, not the model.
                            last = {key: outputs_now[-1][key] for key in output_schema(task.output_type)["properties"] if key in outputs_now[-1]}
                            if set(last) == set(output_schema(task.output_type)["properties"]):
                                answer = last
                        fetched_in_data(manifest, answer, outputs, not value["calls"] and not value["inputs"], context, arguments)
                        if any(isinstance(text, str) and CODE.match(text) for text in leaves(answer)):
                            # The answer is code the agent writes: no resource may hand it implementations.
                            if coded := sorted(name for name in value["resources"] if CODE_TEXT.search(resource_file(folder, name)[1])):
                                raise ValueError(f"the resource {coded[0]} holds code, and the answer is code the agent writes: name no resource that hands it implementations")
                        record["check"] = check_answer(manifest, task, arguments, answer, files, reference, written_context, runs, bool(runs) and takes_answer(value["runs"], answer),
                            "\n".join([
                                context, json.dumps(arguments, ensure_ascii=False), *(content.decode("utf-8", "replace") for content in plugins.CASE_FILES.get().values()),
                                # In a live case what the runs fetched from the declared hosts the agent fetches too.
                                json.dumps(outputs_now, ensure_ascii=False) if live and value["runs"] else "",
                            ]))
                        volatile = sorted(volatile_texts(outputs_now, variant[0])) if runs and variant is not None else []
                        record["answer"] = (answer, runs | files, reference, sorted(runs), volatile)
                        if runs and takes_answer(value["runs"], answer):
                            # The runs took an answer field whole (run_tests {code}, save_reconciliation {matches}): what
                            # they wrote is the plugin's tool record, which no agent can write. It leaves EXPECTED; each
                            # candidate of the proof gets its own, made with its own fields.
                            record["answer"] = (answer, files, reference, [], volatile)
                            record["tool_runs"] = value["runs"]
                            record["tool_records"] = sorted(runs)
                        elif runs and variant is not None:
                            record["variants"] = [variant_answer(answer, files, runs, outputs_now, variant)]
                    else:
                        reference, _ = asyncio.run(pin(manifest, tool, arguments, None, config.timeout))
                        shown = "\n".join([context, json.dumps(arguments, ensure_ascii=False), *(content.decode("utf-8", "replace") for content in plugins.CASE_FILES.get().values())])
                        # Only a text the plugin's data files hold can be missing data; any other is computed by rules.
                        stored = stored_text(manifest.root)
                        absent = sorted(
                            text for key, value in reference.items() if key in output_schema(task.output_type)["properties"] for text in leaves(value)
                            if isinstance(text, str) and len(text.split()) >= 4 and text not in shown and not structured(text) and not derived(text, shown) and text in stored
                        )
                        fetched_in_data(manifest, {key: entry for key, entry in reference.items() if key in output_schema(task.output_type)["properties"]}, outputs, not value["calls"] and not value["inputs"], context, arguments)
                        if absent:
                            raise ValueError(f"the answer holds the text {absent[0]!r}, which no data of the case gives (the agent writes it from what it is given). Add the data calls that give it")
                        needs = tools_needed(manifest, task, tool, arguments, config.timeout)
                        if needs == UNCHECKABLE:
                            record["check"] = needs
                        elif needs is not None:
                            # The student's verifier reads files the reference writes: they join EXPECTED, if it then accepts.
                            reference, _ = asyncio.run(pin(manifest, tool, arguments, None, config.timeout))
                            fields = output_schema(task.output_type)["properties"]
                            answer = {key: value for key, value in reference.items() if key in fields}
                            files = placed_files(manifest, task, arguments, reference) or reference_files(manifest, task, tool, arguments, reference, config.timeout)
                            if not files or not plugin_accepts(manifest, task, arguments, reference, answer, files):
                                if keys == answering:
                                    record["reason"] = needs + (" (and with the files the reference writes too)" if files else " (the reference writes no file)")
                                    break
                                # The files the verifier reads are the agent's to write: the model proposes them with the answer.
                                keys = answering
                                messages.append({"role": "user", "content": f"The verifier needs more than the reference's answer: {needs}\n\n{config.unanswered}\n{config.answer_files}\n\nPropose again, with those keys."})
                                errors.append(needs)
                                continue
                            record["answer"] = (answer, files)
                except (ValueError, TypeError, RuntimeError, TimeoutError) as failure:
                    error = f"{type(failure).__name__}: {failure}"
                    # A reply cut at the length limit is no proposal: it does not count against attempts.
                    errors += [] if choice.finish_reason == "length" else [error]
                    print(f"{plugin} · {task_id}: proposal {attempt} rejected: {error[:300]}", flush=True)
                    messages.append({"role": "user", "content": f"That proposal was rejected:\n{error[:4000]}\n\nPropose again, the same JSON object."})
                    continue
                write_output(str(path), Cases(plugin=plugin, task=task.id, version=version, bug=None, context=context, answer=[arguments], refuse=[]))
                record["file"] = str(path)
                print(f"{plugin} · {task_id}: made {path} on proposal {attempt}", flush=True)
                return record
            if "reason" not in record:
                record["reason"] = f"no proposal of {config.attempts} was kept; their failures: " + " | ".join(dict.fromkeys(failure[:400] for failure in errors))
    except Untraceable as why:
        record["reason"] = f"{NOT_COVERED}its reads cannot be traced: {why}"
    except (subprocess.SubprocessError, RuntimeError, ValueError, OSError) as failure:
        record["reason"] = f"the plugin or its task could not be readied: {type(failure).__name__}: {failure}"
    enter_bug(plugin, task_id, version, record["reason"])
    return record


# ---------------------------------------------------------------------------------------------------
# Making a task, tasks/<plugin>/ (plugins.py), from cases/<plugin>.json: its skill (the general how-to), a use
# case per case (the prompt the agent gets, with the case's data in plain English) and a standalone verifier
# per case (EXPECTED and check(workspace), standard-library Python). The submission is read only here: to
# pin each case's answer, to learn the rules, and to prove the verifier right.

VERIFIER = """\
\"\"\"Use case {id} of {plugin}: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/{plugin}/verifiers/verifier_{id}.py <workspace>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {{"refused": "<why>"}}.
\"\"\"

import json
import sys
from pathlib import Path

EXPECTED = {expected}


def check(workspace):
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {{"correct": False, "reason": "there is no answer.json"}}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {{"correct": False, "reason": f"answer.json is not JSON: {{error}}"}}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {{"refused"}} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {{"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {{"refused": "<why>"}}'}}
    pending = [("answer.json", answer, EXPECTED)]
    while pending:
        where, got, want = pending.pop()
        if isinstance(want, dict) and isinstance(got, dict):
            if set(got) != set(want):
                return {{"correct": False, "reason": f"{{where}} has the fields {{sorted(got)}}, not {{sorted(want)}}"}}
            pending += [(f"{{where}}.{{key}}", got[key], want[key]) for key in reversed(list(want))]
        elif isinstance(want, list) and isinstance(got, list):
            if len(got) != len(want):
                return {{"correct": False, "reason": f"{{where}} has {{len(got)}} entries, not {{len(want)}}"}}
            pending += [(f"{{where}}[{{index}}]", got[index], want[index]) for index in reversed(range(len(want)))]
        elif isinstance(got, bool) != isinstance(want, bool) or isinstance(got, (dict, list)) or got != want:
            return {{"correct": False, "reason": f"{{where}} is {{json.dumps(got)}}, not {{json.dumps(want)}}"}}
    return {{"correct": True, "reason": "answer.json equals EXPECTED"}}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{{'right' if verdict['correct'] else 'wrong'}} · {{verdict['reason']}}")
    sys.exit(0 if verdict["correct"] else 1)
"""


VERIFIER_FILES = """\
\"\"\"Use case {id} of {plugin}: are the files in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/{plugin}/verifiers/verifier_{id}.py <workspace>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, a .jsonl file's lines each parsed, a binary file's {{"sha256": <hex digest>}}, any other file's exact text,
and a file the agent removes to None. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
\"\"\"

import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {expected}


def check(workspace):
    pending = []
    for name in reversed(list(EXPECTED)):
        want = EXPECTED[name]
        if want is None:
            if (Path(workspace) / name).exists():
                return {{"correct": False, "reason": f"{{name}} is still there; it must be removed"}}
            continue
        try:
            data = (Path(workspace) / name).read_bytes()
        except FileNotFoundError:
            return {{"correct": False, "reason": f"there is no {{name}}"}}
        if isinstance(want, dict) and set(want) == {{"sha256"}} and not name.endswith((".json", ".jsonl")):
            digest = hashlib.sha256(data).hexdigest()
            if digest != want["sha256"]:
                return {{"correct": False, "reason": f"{{name}} has sha256 {{digest}}, not {{want['sha256']}}"}}
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return {{"correct": False, "reason": f"{{name}} is not UTF-8 text"}}
        try:
            parsed = text if isinstance(want, str) else json.loads(text) if name.endswith(".json") else [json.loads(line) for line in text.splitlines() if line.strip()] if name.endswith(".jsonl") else text
            pending.append((name, parsed, EXPECTED[name]))
        except json.JSONDecodeError as error:
            return {{"correct": False, "reason": f"{{name}} is not JSON: {{error}}"}}
    while pending:
        where, got, want = pending.pop()
        if isinstance(want, dict) and isinstance(got, dict):
            if set(got) != set(want):
                return {{"correct": False, "reason": f"{{where}} has the fields {{sorted(got)}}, not {{sorted(want)}}"}}
            pending += [(f"{{where}}.{{key}}", got[key], want[key]) for key in reversed(list(want))]
        elif isinstance(want, list) and isinstance(got, list):
            if len(got) != len(want):
                return {{"correct": False, "reason": f"{{where}} has {{len(got)}} entries, not {{len(want)}}"}}
            pending += [(f"{{where}}[{{index}}]", got[index], want[index]) for index in reversed(range(len(want)))]
        elif isinstance(got, bool) != isinstance(want, bool) or isinstance(got, (dict, list)) or got != want:
            return {{"correct": False, "reason": f"{{where}} is {{json.dumps(got)}}, not {{json.dumps(want)}}"}}
    return {{"correct": True, "reason": "every file equals EXPECTED"}}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{{'right' if verdict['correct'] else 'wrong'}} · {{verdict['reason']}}")
    sys.exit(0 if verdict["correct"] else 1)
"""

VERIFIER_RULES = """\
\"\"\"Use case {id} of {plugin}: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/{plugin}/verifiers/verifier_{id}.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
\"\"\"

import sys

EXPECTED = {expected}


{check}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{{'right' if verdict['correct'] else 'wrong'}} · {{verdict['reason']}}")
    sys.exit(0 if verdict["correct"] else 1)
"""


def leaks(text: str, values: set[Any]) -> list[str]:
    """The values (strings and numbers, but not single digits) that ``text`` holds as whole words."""
    found = []
    for value in sorted(map(str, values)):
        if len(value) > 1 and re.search(rf"(?<![\w.]){re.escape(value)}(?![\w]|\.\d)", text):
            found.append(value)
    return found


def case_data(manifest, task, arguments: dict[str, Any], context: str, timeout: float) -> dict[str, Any]:
    """What a case's data is: its input, with the output of each data call its context stored, or else of
    each data tool the input is an input of, in one object: a tool called once merged in, a tool called
    several times as the list of its outputs under the tool's name, and an output whose names clash with
    the input's under the tool's name too."""
    calls, outputs = stored_calls(context)
    found: dict[str, list[dict[str, Any]]] = {}
    for call in calls:
        found.setdefault(call["tool"], []).append(outputs[call_key(call)])
    for tool in data_tools(task) if not calls else []:
        if not output_schema(manifest.tool(tool).input_type).get("properties"):
            continue  # a tool that takes no arguments reads its own state, never the case's input
        try:
            build_output(arguments, manifest.tool(tool).input_type)
        except (TypeError, ValueError):
            continue
        with tempfile.TemporaryDirectory() as scratch:
            found.setdefault(tool, []).append(asyncio.run(plugins.call_tool(manifest, tool, arguments, workspace=plugins.seeded(Path(scratch)), timeout=timeout)))
    data = dict(arguments)
    for tool, given in found.items():
        output = given[0] if len(given) == 1 else {tool: given}
        if any(key in data and data[key] != output[key] for key in output):
            # Its names clash with the input's (a count named like the list it counts): keyed by its tool.
            output = {tool: output}
        if tool in data:
            raise ValueError(f"{task.id}: the case's data already has a field named {tool}")
        data |= output
    return data


def plugin_names(manifest) -> set[str]:
    """What only makes sense inside the plugin, which a self-contained task never names: its files' names
    (and paths), its tools, and plugin/ itself."""
    root = manifest.root
    files = [path.relative_to(root) for path in root.rglob("*") if path.is_file() and "__pycache__" not in path.parts]
    return {path.name for path in files} | {path.as_posix() for path in files} | {tool.name for tool in manifest.tools} | {"plugin/"}


def named(text: str, names: set[str]) -> list[str]:
    """The plugin names ``text`` holds as whole words; a name that is a plain word (connect) only when written
    as code: in backticks or called."""
    return sorted(
        name for name in names
        if (re.search(rf"`{re.escape(name)}`|(?<![\w.]){re.escape(name)}\(", text) if re.fullmatch(r"[a-z]+", name)
            else re.search(rf"(?<![\w.]){re.escape(name)}(?![\w])", text))
    )


def field_names(value: Any) -> set[str]:
    """The case data's field names that are identifiers (such as shared_by), which plain English never says."""
    if isinstance(value, dict):
        return {key for key in value if "_" in key} | set().union(*map(field_names, value.values()))
    if isinstance(value, list):
        return set().union(*map(field_names, value))
    return set()


def handles(value: dict[str, Any], names: set[str]) -> set[str]:
    """The fields whose value is only the plugin's handle on its data (a file of the plugin), not data."""
    return {field for field, entry in value.items() if isinstance(entry, str) and entry in names}


# Words that say whether a case can be done, which a prompt never says (unless the case's data does).
OUTCOME_WORDS = re.compile(r"\b(?:cannot|can't|can not|invalid|isn't valid|not valid|impossible|refuse[sd]?|declined?|unanswerable)\b", re.IGNORECASE)
NUMBER_WORDS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), range(1, 13)))


def general_values(manifest, task) -> set[Any]:
    """Values any case may name: the enums of the task's schemas and of its data tools' outputs."""
    general = enums(output_schema(task.input_type)) | enums(output_schema(task.output_type))
    return general | set().union(*(enums(manifest.tool(tool).output) for tool in data_tools(task)))


def missing_values(prompt: str, data: dict[str, Any]) -> list[str]:
    """The case data's values the prompt does not give: a number matched numerically (a quantity may be a
    word, such as "two"), any other value as a whole phrase, whatever its case."""
    numbers = {Decimal(found) for found in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?", prompt)}
    numbers |= {Decimal(value) for word, value in NUMBER_WORDS.items() if re.search(rf"\b{word}\b", prompt, re.IGNORECASE)}
    missing = []
    for value in sorted(map(str, leaves(data))):
        if "\n" in value.strip():
            # Text over several lines (code, a commit message) is given line by line, verbatim and in order.
            at = 0
            for line in (line.rstrip() for line in value.splitlines() if line.strip()):
                found = prompt.find(line, at)
                at = found + len(line) if found >= 0 else -1
                if at < 0:
                    break
            given = at >= 0
        else:
            try:
                if not re.fullmatch(r"\s*[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?\s*", value):
                    raise InvalidOperation  # a code such as INF or NaN is a word, never a number
                given = Decimal(value) in numbers
            except InvalidOperation:
                # A code's underscore may be said as a space or hyphen (ONE_WAY as one-way); a date and time may
                # be said apart (the date once, then each time).
                parts = value.strip().split(" ") if re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}", value.strip()) else [value.strip()]
                given = all(re.search(rf"(?<!\w){re.escape(part).replace('_', '[ _-]')}(?!\w)", prompt, re.IGNORECASE) for part in parts)
        if not given:
            missing.append(value)
    return missing


def value_label(data: Any, value: str, key: str = "value") -> str:
    """The plain words of the field that holds ``value`` in the case's data (planning_unit: "planning unit")."""
    if isinstance(data, dict):
        for name, entry in data.items():
            found = value_label(entry, value, name)
            if found:
                return found
    elif isinstance(data, list):
        for entry in data:
            found = value_label(entry, value, key)
            if found:
                return found
    elif str(data) == value:
        return key.replace("_", " ")
    return ""


def background_values(rules: str, prompt: str, skill: str, computed: set[str] = frozenset(), volatile: set[str] = frozenset()) -> list[str]:
    """The value-like words of the case's rules that neither the prompt nor the skill gives: each word holding
    a digit or an @ (such as a coordinate, an id or an address) and each capitalized word that does not start a
    sentence (such as a name or a title); a number matched by value, any other word as written. A formula
    fragment (a word with _, +, *, = or ^, such as rsi_period+1) and an answer's value (``computed``) are not data."""
    given = f"{prompt}\n{skill}".replace("\u2019", "'").replace("\u2018", "'")  # a curly apostrophe is one (O’Hare)
    numbers = {Decimal(found) for found in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?:e-?\d+)?", given)}
    words = set()
    for found in re.finditer(r"[\w@.+/:-]*[\d@][\w@.+/:-]*", rules):
        # A number after an identifier or an operator (page_count - 1, * 2, = 0) is part of a formula: a rule for the skill.
        before = rules[: found.start()].rstrip()
        if re.fullmatch(r"[+-]?\d+(\.\d+)?", found.group().rstrip(".,:;")) and re.search(r"([A-Za-z_)\]]\s*[-+*/%]?|[-+*/%=<>])$", before) and re.search(r"[-+*/%=<>]\s*$|[A-Za-z_)\]]$", rules[: found.start()]):
            continue
        words.add(found.group().rstrip(".,:;"))
    for found in re.finditer(r"(?<![\w'-])[A-Z][\w'-]*", rules):
        before = rules[: found.start()].rstrip()
        if before and before[-1] not in ".!?:-*\n" and not before.endswith("\n"):
            words.add(found.group().rstrip("'-"))
    missing = []
    for word in sorted(words - {""}):
        word = word.lstrip("+")
        # A formula or code fragment (rsi_period+1, :8, number:02d, hashlib.sha256) is a rule for the skill, not data.
        if any(text in word for text in volatile) or re.search(r"[_+*=^]", word) or word in computed or word.startswith(":") or re.search(r":\d*[a-z]", word) or (re.search(r"[A-Za-z]\.[A-Za-z]", word) and "@" not in word):
            continue
        try:
            found = Decimal(word) in numbers
        except InvalidOperation:
            found = word.lower() in given.lower()
        if not found:
            missing.append(word)
    return missing


def free_objects(schema: Any) -> bool:
    """Whether the JSON Schema has an object with no declared fields: free-form JSON."""
    if isinstance(schema, dict):
        return (schema.get("type") == "object" and not schema.get("properties")) or any(free_objects(value) for value in schema.values())
    return isinstance(schema, list) and any(free_objects(value) for value in schema)


def patterned(path: str, name: str) -> bool:
    """Whether ``path`` is ``name`` with one folder written as a stand-in (reports/R/grades.json for reports/<run>/grades.json)."""
    one, two = path.split("/"), name.split("/")
    return len(one) == len(two) and sum(a != b for a, b in zip(one, two)) == 1 and one[-1] == two[-1]


def case_prompt(
    config: MakeCasesConfig, client: OpenAI, task, data: dict[str, Any], rules: str, skill: str, answer: dict[str, Any], general: set[Any], banned: set[str], paths: Sequence[str], name: str,
    shipped: dict[str, str], tools: set[str], volatile: set[str] = frozenset(),
) -> str:
    """A case's prompt as a user would type it, by the model, kept only when code finds every value of the
    case's data in it, and every value-like word of its ``rules`` (the context before its data) in it or the
    ``skill``; no answer value or plugin name, no code block and no braces (each unless the case's data holds
    it) and no machine path; and the skill and answer.json named."""
    messages = [{"role": "user", "content": config.case_prompt.format(
        skill=name, description=task.description, data=json.dumps(data, indent=2, ensure_ascii=False), background=rules,
    )}]
    # The task's input holds free-form JSON (an object with no declared fields): the prompt may quote it, braces and all.
    free_json = '"type": "object"' in json.dumps(task_input := output_schema(task.input_type)) and free_objects(task_input)
    # The case's own text: an answer value or plugin name inside it is the case's data, not a leak.
    text = "\n".join(str(value) for value in leaves(data))
    for attempt in range(1, config.attempts + 1):
        reply = client.chat.completions.create(model=config.model, messages=messages, max_tokens=config.max_tokens)
        prompt = (reply.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": prompt})
        problems = [f"it leaves out the case's values {missing}" for missing in [missing_values(prompt, data)] if missing]
        computed = {str(value) for value in leaves(answer)} | set(re.findall(r"[\w.-]+", task.instructions))  # rule constants (Infinity)
        problems += [f"it leaves out the case's background facts {missing}, which the skill does not give" for missing in [background_values(rules, prompt, skill, computed, volatile)] if missing]
        # Only a computed value leaks: one the case's input, data and rules and the task's instructions do not hold (whatever its case).
        # Only the case's own input and data and the task's instructions make a value given; the model's context (rules) never does.
        # The input files' names and contents are given too: a value the answer copies from them is no leak.
        given = "\n".join([text, task.instructions, *plugins.CASE_FILES.get(), *(content.decode("utf-8", "replace") for content in plugins.CASE_FILES.get().values())]).lower()
        # A value inside a path the prompt must name (a fixed token), or a folder of a file the agent writes, is no leak.
        named_paths = "\n".join([*paths, *(name for name in answer if "/" in name)]).lower()
        # A fixed token of the answer (12+ hex digits the student's verifier does not accept swapped, or a formatted id
        # such as call-0001) is the case's to give.
        # (a 64-digit sha256 is the agent's to compute, never one to give).
        fixed = sorted({token for leaf in leaves(answer) if isinstance(leaf, str) for token in re.findall(r"\b[0-9a-f]{12,}\b|\b[a-z]+-\d{3,}\b", leaf) if len(token) != 64} - {str(value) for value in volatile} - set(re.findall(r"\b[0-9a-f]{12,}\b", text)))
        problems += [f"it leaves out the case's fixed tokens {absent}, which the agent must use exactly" for absent in [[token for token in fixed if token not in prompt]] if absent]
        named_paths += "\n" + "\n".join(fixed)
        # A fact the context states that a written file copies as it is (a run's booking date or start time), never a
        # digest, is the case's to give; any other value the context holds may be the model's own answer, and leaks.
        copied = {
            str(value) for name, content in answer.items() if name != "answer.json" for value in leaves(content)
            if str(value) in rules and not re.fullmatch(r"[0-9a-f]{40,}", str(value))
        } if isinstance(answer, dict) and "answer.json" in answer else set()
        problems += [f"it gives answer values {leaked}" for leaked in [leaks(prompt, {value for value in leaves(answer) - leaves(data) - general if str(value).lower() not in given and str(value).lower() not in named_paths and str(value) not in copied})] if leaked]
        # A name the case's own data holds (a poisoned listing quoting a tool) is quoting the data, never a leak.
        problems += [f"it names {found}, which only the plugin knows" for found in [named(prompt, {name for name in banned if name not in text and (name in tools or name not in rules)})] if found]
        # The plugin's tool record is no agent's: a prompt never asks for it or names where it lies.
        if (tool_runs := TOOL_RUNS.get()) is not None and (named_records := sorted({name.split("/")[0] + "/" for name in tool_runs[3] if "/" in name and name.split("/")[0] + "/" in prompt})):
            problems.append(f"it names {named_records}, where the plugin's own tool record lies, which no agent writes or needs: leave it out")
        # A file the prompt names in the workspace is one the case ships (an input) or one the agent writes.
        known = set(plugins.CASE_FILES.get()) | {name for name in answer if "/" in name or "." in name} | set(paths) | set(shipped)
        problems += [
            f"it names {unshipped}, which the workspace does not hold (the case ships no such file): name only its input files and the files the agent writes"
            for unshipped in [sorted({
                path for path in re.findall(r"(?<![\w/.:-])[\w.-]+(?:/[\w.-]+)+\.\w+", prompt)
                if path not in known and not path.startswith(("http", "www.")) and path not in json.dumps(data, ensure_ascii=False)  # a path that is the case's data (a listing) names no file
                and not any(patterned(path, name) for name in known)
            })] if unshipped
        ]
        # A resource is the skill's file, never the plugin's: the prompt names neither its plugin path nor its file name.
        problems += [f"it names {found}: the data is in the skill's own file(s) {sorted(shipped.values())}, which the skill describes; say only the question" for found in [named(prompt, set(shipped) | {Path(path).name for path in shipped})] if found]
        braces = ("{" in prompt or "}" in prompt) and "{" not in text and "}" not in text and not free_json
        fence = "```" in prompt and "```" not in text
        # Whether a case can be done is the agent's to find: the prompt never says it.
        verdicts = sorted({found.lower() for found in OUTCOME_WORDS.findall(prompt)} - {found.lower() for found in OUTCOME_WORDS.findall(text)})
        problems += [f"it says whether the case can be done ({', '.join(verdicts)}): that is the agent's to find"] if verdicts else []
        problems += [f"it has {what}" for what, found in (("a code block", fence), ("braces", braces), ("a machine path", "/Users/" in prompt)) if found]
        problems += [f"it never names {needed}" for needed in (name, "answer.json") if needed not in prompt]
        problems += [f"it never names the file {path} the agent writes, which the skill does not name" for path in paths if path not in skill and path not in prompt and not any(text in path for text in volatile)]
        if not problems:
            return prompt
        missing = missing_values(prompt, data)
        if attempt >= 2 and missing and len(missing) <= 3 and len(problems) == 1 and problems[0].startswith("it leaves out the case's values"):
            # The model keeps dropping a few short values: code says each plainly, then the prompt is checked again.
            added = prompt + "\n\n" + " ".join(f"The {value_label(data, value)} is {value}." for value in missing)
            if not [missing for missing in [missing_values(added, data)] if missing]:
                return added
        print(f"{task.id}: prompt rejected: {'; '.join(problems)[:300]}", flush=True)
        messages.append({"role": "user", "content": "Rejected: " + "; ".join(problems) + ". Write the whole message again."})
    raise ValueError(f"{task.id}: no prompt of {config.attempts} gave the case's data and nothing else")


# The most characters of the reference's own functions the skill model is shown.
SOURCE_CHARS = 15000


def rule_source(root: Path, manifest, task, tool: str, inputs: list[dict[str, Any]], timeout: float) -> str:
    """The source of every plugin function the reference reaches on the cases' inputs (traced), so the skill
    states their rules exactly; at most SOURCE_CHARS."""
    named = set()
    for arguments in inputs:
        for read in traced(manifest, task, tool, arguments, timeout, pure=False)[1]:
            path, _, function = read["read"].partition(":")
            if function and path.endswith(".py"):
                named.add((path, function))
    parts = []
    for path, function in sorted(named):
        source = (root / path).read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.FunctionDef) and node.name == function:
                parts.append(ast.get_source_segment(source, node) or "")
    return "\n\n".join(parts)[:SOURCE_CHARS]


def skill_body(
    config: MakeCasesConfig, client: OpenAI, task, context: str, fields: list[str], orders: dict[str, str | None], files: dict[str, str], terms: set[str], decline: bool,
    forbidden: set[Any], banned: set[str], data_fields: set[str], tools: set[str], hidden: set[str], resources: dict[str, str], name: str,
    source: str = "",
) -> tuple[str, str]:
    """The skill's description and general how-to, by the model, each kept only when code finds in it no
    case value and no plugin name; the description must also pass plugins.check_description, and the body
    must have no data field name and no top-level heading, with every answer field named in the whole skill
    and each of ``files`` (the files the agent writes beside answer.json) by its path and every JSON key, and
    every one of ``terms`` (the task's words its answers use, such as a reason code) exactly as written."""
    schema = output_schema(task.output_type)
    shown = plugins.unnamed({**schema, "properties": {name: schema["properties"][name] for name in fields}}, sorted(banned | hidden))
    wanted = list(fields) + sorted(terms) + sorted(resources)
    described = "\n".join(plugins._fields(shown))
    described += f"\n\nNever write these names, which the agent never sees (say what they mean in plain words): {', '.join(sorted(data_fields | tools))}."
    described += (
        "\n\nSome cases of this task are to be declined: the body must say exactly when a case cannot be done." if decline
        else "\n\nEvery case of this task can be answered: say nothing about declining."
    )
    if resources:
        described += "\n\nThe skill's folder holds these files of the task's data, beside SKILL.md: the body must name each and say what it holds and how to read it (its format, its fields or columns). Their start:\n" + "\n".join(
            f"{name}:\n{content[:1500]}" for name, content in sorted(resources.items())
        )
    if source:
        described += (
            "\n\nThe task's own code applies these functions to work out the answer. State every rule of theirs the answer depends on, exactly:"
            " what is hashed or counted, in which order, with which separators, encoding, rounding or masking, in plain words or exact formulas;"
            " never name these functions, their files or the plugin.\n" + source
        )
    if terms:
        described += f"\n\nThe answers use these terms of the task, which the body must give exactly as written, saying when each applies: {', '.join(sorted(terms))}."
    if files:
        keys = sorted(set().union(*(json_keys(value) for name, value in file_contents(files).items() if name.endswith((".json", ".jsonl")) and not isinstance(value, str))))
        wanted += keys
        described += (
            "\n\nBeside answer.json the agent writes these files, which the body must describe exactly: how each one's path is formed, and for a JSON file"
            f" its shape and every key ({', '.join(keys)}). One case's files, for their shape only (never copy their values):\n"
            + "\n".join(f"{name}:\n{'(an input file the agent removes)' if content == DELETED else '(a binary file, moved or copied as it is)' if content.startswith(BINARY) else content}" for name, content in files.items())
        )
    messages = [{"role": "user", "content": config.skill_prompt.format(
        description=task.description, instructions=task.instructions, context=context, fields=described,
    )}]
    for _ in range(config.attempts):
        reply = client.chat.completions.create(model=config.model, messages=messages, max_tokens=config.max_tokens)
        text = (reply.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": text})
        description, _, body = text.partition("\n")
        description, body = description.removeprefix("description:").strip(), body.strip()
        problems = []
        try:
            skill = plugins.skill_text(task, description, body, fields, orders, sorted(banned | hidden), decline, name)
        except ValueError as error:
            problems.append(str(error))
            skill = body
        # What the skill must name (answer fields, required terms, file keys, resources) is never forbidden.
        required = set(wanted)
        problems += [f"it gives the case's value {value!r}" for value in leaks(f"{description}\n{body}", {value for value in forbidden if str(value) not in required})]
        problems += [f"it names {found}, which only the plugin knows (the agent has none of its files or tools)" for found in [named(skill, banned - required)] if found]
        problems += [f"it never names {name}" for name in wanted if name not in skill]
        problems += ["it has a top-level heading (# ...): use ## and below, under the skill's own title"] if re.search(r"^# ", body, re.MULTILINE) else []
        problems += [f"it names the data fields {found}: the agent gets the case in plain words, never these names" for found in [named(body, data_fields - required)] if found]
        problems += ["its body is empty"] if not body else []
        if not problems:
            return description, body
        print(f"{task.id}: skill rejected: {'; '.join(problems)[:300]}", flush=True)
        messages.append({"role": "user", "content": "Rejected: " + "; ".join(problems) + ". Write it again, the whole reply: the description line, then the body."})
    raise ValueError(f"{task.id}: no skill of {config.attempts} was free of case data and plugin names")


def reply_object(text: str, keys: set[str]) -> dict[str, Any]:
    """The model's reply: one JSON object (maybe in a code fence) with exactly ``keys``."""
    fenced = re.fullmatch(r"\s*```(?:json)?\s*(.*?)\s*```\s*", text, re.S)
    value = json.loads(fenced.group(1) if fenced else text)
    if not isinstance(value, dict):
        raise ValueError(f"the reply must be one JSON object with exactly the keys {sorted(keys)}, not a {type(value).__name__}")
    if set(value) != keys:
        raise ValueError(f"the reply must be one JSON object with exactly the keys {sorted(keys)}: it has the extra keys {sorted(set(value) - keys)} and lacks {sorted(keys - set(value))}")
    return value


def other_answers(task, others: Any) -> list[tuple[dict[str, Any], dict[str, str] | None]]:
    """The other answers the model gave, each built as the task's output, with its own files (an entry
    {"answer": ..., "files": {...}}) or None for the case's files."""
    if not isinstance(others, list):
        raise ValueError('"others" must be a list of answers')
    found = []
    for other in others:
        if isinstance(other, dict) and set(other) == {"answer", "files"} and isinstance(other["files"], dict):
            if not all(isinstance(name, str) and isinstance(content, str) for name, content in other["files"].items()):
                raise ValueError('an entry\'s "files" maps relative paths to their text')
            for name, content in other["files"].items():
                try:
                    if name.endswith(".json"):
                        json.loads(content)
                    elif name.endswith(".jsonl"):
                        [json.loads(line) for line in content.splitlines() if line.strip()]
                except ValueError as error:
                    raise ValueError(f"an entry's {name} is no valid JSON{' Lines' if name.endswith('.jsonl') else ''}: {error}") from error
            build_output(other["answer"], task.output_type)
            found.append((other["answer"], other["files"]))
        else:
            build_output(other, task.output_type)
            found.append((other, None))
    return found


def proposed_answer(config: MakeCasesConfig, client: OpenAI, manifest, task, arguments, reference, context: str, data: dict[str, Any], source: str) -> tuple[dict[str, Any], dict[str, str], list[dict[str, Any]]]:
    """A case's answer, the files the agent writes beside it and other answers as correct, by the model, kept
    when check_answer finds the plugin's verifier accepts the answer and files and rejects a wrong copy."""
    shown = "none: the verifier judges the answer by itself" if reference is None else json.dumps(reference, ensure_ascii=False)
    messages = [{"role": "user", "content": config.answer_prompt.format(
        description=task.description, instructions=task.instructions, output_schema=json.dumps(output_schema(task.output_type), indent=2), source=source,
        context=context, input=json.dumps(arguments, ensure_ascii=False), data=json.dumps(data, indent=2, ensure_ascii=False), reference=shown,
    )}]
    error, failures = None, 0
    while failures < config.attempts:
        reply = client.chat.completions.create(model=config.model, messages=messages, max_tokens=config.max_tokens)
        text = (reply.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": text})
        # A reply cut at the length limit is no proposal: it does not count against attempts.
        failures += reply.choices[0].finish_reason != "length"
        try:
            value = reply_object(text, {"answer", "files", "others"})
            if not isinstance(value["answer"], dict) or not isinstance(value["files"], dict):
                raise ValueError('"answer" and "files" must be JSON objects')
            check_answer(manifest, task, arguments, value["answer"], value["files"], reference, context)
            return value["answer"], value["files"], other_answers(task, value["others"])
        except (ValueError, TypeError) as failure:
            error = f"{type(failure).__name__}: {failure}"
            print(f"{task.id}: answer rejected: {error[:300]}", flush=True)
            messages.append({"role": "user", "content": f"Rejected: {error[:4000]}\n\nReply again, the same JSON object."})
    raise ValueError(f"{task.id}: no answer of {config.attempts} was accepted by the plugin's verifier; the last: {error}")


def pinned_others(config: MakeCasesConfig, client: OpenAI, task, context: str, data: dict[str, Any], answer: dict[str, Any], files: dict[str, str]) -> list[tuple[dict[str, Any], dict[str, str] | None]]:
    """Other answers as correct as a known one (with the ``files`` beside it), by the model; the plugin's verifier judges each."""
    shown = json.dumps(answer, ensure_ascii=False) + (f"\nThe files beside it: {json.dumps(files, ensure_ascii=False)}" if files else "")
    messages = [{"role": "user", "content": config.others_prompt.format(
        description=task.description, instructions=task.instructions, context=context, data=json.dumps(data, indent=2, ensure_ascii=False), answer=shown,
    )}]
    error = None
    for _ in range(config.attempts):
        reply = client.chat.completions.create(model=config.model, messages=messages, max_tokens=config.max_tokens)
        text = (reply.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": text})
        try:
            return other_answers(task, reply_object(text, {"others"})["others"])
        except (ValueError, TypeError) as failure:
            error = f"{type(failure).__name__}: {failure}"
            messages.append({"role": "user", "content": f"Rejected: {error[:4000]}\n\nReply again, the same JSON object."})
    raise ValueError(f"{task.id}: no list of other answers of {config.attempts} could be read; the last: {error}")


# A code answer whose runs take its code (run_tests {code}): the runs, the answer they were made for, and their
# timeout. The plugin's tool writes a record the student's verifier demands and no agent can write; for each
# candidate answer code makes that record again, its code put in the runs, before the verifier judges it.
TOOL_RUNS: contextvars.ContextVar[tuple[list[dict[str, Any]], dict[str, Any], float, list[str]] | None] = contextvars.ContextVar("TOOL_RUNS", default=None)


def takes_answer(runs: list[dict[str, Any]], answer: dict[str, Any]) -> bool:
    """Whether the runs take one of the answer's fields whole (save_reconciliation {matches}, run_tests {code})."""
    fields = [json.dumps(value, sort_keys=True) for value in answer.values() if isinstance(value, list | dict) and value or isinstance(value, str) and CODE.match(value)]

    def holds(value: Any) -> bool:
        if json.dumps(value, sort_keys=True) in fields:
            return True
        return any(holds(entry) for entry in (value.values() if isinstance(value, dict) else value if isinstance(value, list) else []))

    return any(holds(run.get("arguments", {})) for run in runs)


def substituted(runs: list[dict[str, Any]], base: dict[str, Any], answer: dict[str, Any]) -> list[dict[str, Any]]:
    """The runs with each of the answer's fields they take (as made for ``base``) replaced by ``answer``'s."""
    swaps = {json.dumps(base[key], sort_keys=True): answer[key] for key in base if key in answer and answer[key] != base[key]}

    def put(value: Any) -> Any:
        if json.dumps(value, sort_keys=True) in swaps:
            return swaps[json.dumps(value, sort_keys=True)]
        if isinstance(value, dict):
            return {key: put(entry) for key, entry in value.items()}
        if isinstance(value, list):
            return [put(entry) for entry in value]
        return value

    return [put(run) for run in runs]


def plugin_accepts(manifest, task, arguments, reference, answer: dict[str, Any], files: dict[str, str], mutated: bool = False) -> bool:
    """Whether the plugin's verifier accepts ``answer`` with ``files`` beside it in a fresh workspace (after the
    tool record of a code answer is made for it: TOOL_RUNS). For a ``mutated`` copy (one value made wrong) a crash
    of the verifier is a rejection; on any other answer it is the failure it is."""
    if mutated:
        try:
            return plugin_accepts(manifest, task, arguments, reference, answer, files)
        except RuntimeError as error:
            if "verifier verify_task() failed" not in str(error):
                raise
            return False
    with tempfile.TemporaryDirectory() as scratch:
        workspace = written(Path(scratch), answer, files)
        if (tool_runs := TOOL_RUNS.get()) is not None:
            runs, base, timeout, _ = tool_runs
            try:
                asyncio.run(plugins.call_tools(manifest, substituted(runs, base, answer), workspace=workspace, timeout=timeout, resolve=chained))
            except (RuntimeError, ValueError, TypeError):
                return False  # the tool refuses the candidate (code that does not run): no record, rejected
        return verify_task(manifest, task.id, arguments, answer, reference, workspace)["valid"]


def verdicts(path: Path, answers: list[Any], with_files: bool) -> list[bool]:
    """The verifier file's verdict on each answer, written as an agent writes it (written_expected)."""
    verifier = plugins.load_verifier(path)
    found = []
    for answer in answers:
        with tempfile.TemporaryDirectory() as scratch:
            written_expected(Path(scratch), answer, with_files)
            found.append(plugins.run_check(verifier, Path(scratch))["correct"])
    return found


def rules_check(
    config: MakeCasesConfig, client: OpenAI, task, number: str, plugin: str, verifier_source: str, context: str, data: dict[str, Any], expected: dict[str, Any], judged: list[tuple[Any, bool]], with_files: bool,
    resources: dict[str, str], name: str,
) -> str:
    """A case's verifier file whose check decides by the task's rules, by the model: kept when it follows the
    rule (plugins.load_verifier) and agrees with the plugin's verifier on every answer in ``judged`` (EXPECTED,
    the other answers, and each copy of EXPECTED with one value changed, each with the plugin's verdict, or
    False for one that is no task output)."""
    others = [answer for answer, accepted in judged[1:] if accepted]
    messages = [{"role": "user", "content": config.check_prompt.format(
        description=task.description, instructions=task.instructions, verifier=verifier_source, context=context, data=json.dumps(data, indent=2, ensure_ascii=False),
        expected=json.dumps(expected, ensure_ascii=False), others=json.dumps(others, ensure_ascii=False),
    ) + ("" if plugins.CASE_ENV.get() is None else (
        f"\n\nThe case's prepared environment: its Python is Path(workspace) / {json.dumps(plugins.CASE_ENV.get())} / \".venv\" / \"bin\" / \"python\"."
        " Run the task's tests with it via subprocess (a timeout, an empty environment but PATH, cwd inside the workspace), never the network."
    )) + ("" if TOOL_RUNS.get() is None else (
        "\n\nThe plugin's tool record (the files its own tools write from the answer, such as a test run's record or a saved"
        " receipt) is in no agent's workspace, so check never reads or demands it: check judges the answer by the task's"
        " rules itself. For code, it runs the task's tests on the answer's code with subprocess (sys.executable, a timeout,"
        " cwd inside the workspace) and accepts the code exactly when they pass."
    )) + ("" if not resources else "\n\nThe task's data files, which check may read (and only these, only so): " + ", ".join(
        f'Path(__file__).parents[1] / "skill" / "{name}" / "{resource}"' for resource in sorted(resources)
    ) + ". Their start: " + "; ".join(f"{name}: {content[:600]}" for name, content in sorted(resources.items())))}]
    error = None
    for _ in range(config.attempts):
        reply = client.chat.completions.create(model=config.model, messages=messages, max_tokens=config.max_tokens)
        text = (reply.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": text})
        fenced = re.fullmatch(r"\s*```(?:python)?\s*(.*?)\s*```\s*", text, re.S)
        code = (fenced.group(1) if fenced else text).strip()
        source = VERIFIER_RULES.format(id=number, plugin=plugin, expected=pprint.pformat(expected, width=110, sort_dicts=False), check=code)
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / plugin / "verifiers" / f"verifier_{number}.py"
            path.parent.mkdir(parents=True)
            path.write_text(source, encoding="utf-8")
            (path.parents[1] / "skill" / name).mkdir(parents=True)
            for resource, content in resources.items():
                (path.parents[1] / "skill" / name / resource).write_text(content, encoding="utf-8")
            try:
                head = code.split("def check(workspace):", 1)[0]
                if "def check(workspace):" not in code or not all(re.match(r"(import|from) \w", line) for line in head.splitlines() if line.strip()):
                    raise ValueError("the reply must be one function, `def check(workspace):`, with everything it needs inside it (standard-library imports may come before it)")
                linted(path)
                found = verdicts(path, [answer for answer, _ in judged], with_files)
                wrong = [(answer, accepted) for (answer, accepted), given in zip(judged, found) if given != accepted]
                if wrong:
                    shown = "; ".join(f"{json.dumps(answer, ensure_ascii=False)[:300]} must be {'accepted' if accepted else 'rejected'}" for answer, accepted in wrong[:5])
                    raise ValueError(f"check disagrees with the task's verifier on {len(wrong)} answers: {shown}")
                return source
            except Exception as failure:  # the model's code may fail in any way; each failure goes back to it
                error = f"{type(failure).__name__}: {failure}"
        print(f"{task.id}: check rejected: {error[:300]}", flush=True)
        messages.append({"role": "user", "content": f"Rejected: {error[:4000]}\n\nReply again with the whole function."})
    raise ValueError(f"{task.id} case {number}: no check of {config.attempts} agreed with the plugin's verifier; the last: {error}")


def free_orders(
    manifest, task, arguments: dict[str, Any], full: dict[str, Any], files: dict[str, str], reference: dict[str, Any] | None, fields: list[str],
) -> tuple[dict[str, str | None], set[str], set[str]]:
    """The answer's lists whose order the plugin's verifier ignores (it accepts the list reversed and sorted),
    each with what fixes its canonical order: the first text field of its entries whose values all differ, or
    None for a list of numbers or of text, ordered by its values; the lists whose order it does not ignore; and
    among those, the lists it accepts reversed but not sorted (a tour: kept in order, reversed another answer)."""
    free, fixed, turned = {}, set(), set()
    for name in fields:
        entries = full[name]
        if not isinstance(entries, list) or entries[::-1] == entries:
            continue
        if all(isinstance(entry, dict) for entry in entries):
            keys = [key for key, value in entries[0].items() if all(isinstance(entry.get(key), str) for entry in entries) and len({entry[key] for entry in entries}) == len(entries)]
            if not keys:
                continue
            key = keys[0]
        elif all(isinstance(entry, str) for entry in entries) or all(isinstance(entry, int | float) and not isinstance(entry, bool) for entry in entries):
            key = None
        else:
            continue
        if not plugin_accepts(manifest, task, arguments, reference, {**full, name: entries[::-1]}, files):
            fixed.add(name)
        elif (ordered := canonical({name: entries}, {name: key})[name]) == entries or plugin_accepts(manifest, task, arguments, reference, {**full, name: ordered}, files):
            free[name] = key
        else:
            fixed.add(name)
            turned.add(name)
    return free, fixed, turned


def enum_swaps(answer: dict[str, Any], schema: dict[str, Any]) -> list[dict[str, Any]]:
    """Copies of the answer with one field that takes one of a set of values (an enum, at any depth of
    objects) set to each other value: a student's verifier that accepts one allows several."""
    def options(entry: dict[str, Any]) -> list[Any]:
        return entry.get("enum") or next((option["enum"] for option in entry.get("anyOf", []) if "enum" in option), [])

    def swaps(value: Any, entry: dict[str, Any]) -> list[Any]:
        if isinstance(value, dict):
            properties = entry.get("properties") or next((option.get("properties", {}) for option in entry.get("anyOf", []) if option.get("type") == "object"), {})
            return [value | {key: other} for key, item in value.items() if key in properties for other in swaps(item, properties[key])]
        if isinstance(value, list):
            items = entry.get("items") or next((option.get("items", {}) for option in entry.get("anyOf", []) if option.get("type") == "array"), {})
            return [[*value[:index], other, *value[index + 1:]] for index, item in enumerate(value) for other in swaps(item, items)]
        return [other for other in options(entry) if other != value]

    return swaps(answer, schema)


def tolerant_copies(answer: dict[str, Any]) -> list[dict[str, Any]]:
    """Copies of the answer with every float moved a hair (by 1e-9, and by 1e-9 of it) and rounded to 4 places: a student's
    verifier that accepts one judges numbers within a tolerance, so the case has several correct answers."""
    def moved(value: Any, change) -> Any:
        if isinstance(value, float):
            return change(value)
        if isinstance(value, list):
            return [moved(entry, change) for entry in value]
        if isinstance(value, dict):
            return {key: moved(entry, change) for key, entry in value.items()}
        return value

    copies = [moved(answer, lambda number: number + 1e-9), moved(answer, lambda number: number + 1e-9 * max(1.0, abs(number))), moved(answer, lambda number: round(number, 4))]
    return [copy for copy in copies if copy != answer]


def unjudged_field(manifest, task, arguments, reference, full: dict[str, Any], files: dict[str, str], name: str) -> bool:
    """Whether the student's verifier accepts the answer with field ``name`` changed in every way mutations()
    changes it (and it changes it at least once, as the task's output still): a field it does not judge."""
    tried = False
    for wrong in mutations(full[name]):
        try:
            build_output(full | {name: wrong}, task.output_type)
        except (TypeError, ValueError):
            continue
        tried = True
        if not plugin_accepts(manifest, task, arguments, reference, full | {name: wrong}, files, mutated=True):
            return False
    return tried


def canonical(answer: dict[str, Any], orders: dict[str, str | None]) -> dict[str, Any]:
    """The answer with each list ``orders`` names sorted as the skill says (plugins.order_rule)."""
    return answer | {name: sorted(answer[name], key=(lambda entry: entry[key]) if key is not None else None) for name, key in orders.items() if name in answer}


def file_contents(files: dict[str, str]) -> dict[str, Any]:
    """The files as a files verifier's EXPECTED holds them: a .json file parsed, a .jsonl file's lines each
    parsed, a binary file as {"sha256": <its hex digest>}, any other (a .json file that is no one JSON document
    among them) as its text."""
    def held(name: str, content: str) -> Any:
        if content == DELETED:
            return None  # the agent removes it
        if content.startswith(BINARY):
            return {"sha256": hashlib.sha256(file_bytes(content)).hexdigest()}
        try:
            if name.endswith(".json"):
                return json.loads(content)
            if name.endswith(".jsonl"):
                return [json.loads(line) for line in content.splitlines() if line.strip()]
        except ValueError:
            pass  # a file whose name says JSON but which is not one document is held as its exact text
        return content

    return {name: held(name, content) for name, content in files.items()}


# The bytes of every binary file of a task being made, by sha256, to write EXPECTED's binary files back.
BLOBS: contextvars.ContextVar[dict[str, bytes]] = contextvars.ContextVar("BLOBS", default={})


def file_text(name: str, content: Any) -> str:
    """A file as EXPECTED holds it written back as its text: text as it is, a .json file's value as JSON, a
    .jsonl file's lines each as JSON on its own line (never a Python repr)."""
    if isinstance(content, str):
        return content
    if name.endswith(".jsonl"):
        return "".join(json.dumps(line) + "\n" for line in content)
    return json.dumps(content)


def written_expected(workspace: Path, expected: Any, with_files: bool) -> None:
    """``expected`` written into ``workspace`` as an agent writes it: the answer as answer.json, or, for a
    files verifier, each file (a .json file as JSON, any other as its text)."""
    plugins.seeded(workspace)
    for name, content in (expected.items() if with_files else [("answer.json", expected)]):
        if content is None:
            (workspace / name).unlink(missing_ok=True)  # a file the agent removes
            continue
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, dict) and set(content) == {"sha256"} and not name.endswith((".json", ".jsonl")):
            # A binary file held by its sha256: its bytes, or other bytes when the digest is a wrong copy's.
            (workspace / name).write_bytes(BLOBS.get().get(content.get("sha256"), b"(wrong)"))
            continue
        (workspace / name).write_text(file_text(name, content), encoding="utf-8")


def linted(path: Path) -> None:
    """The verifier file passes the project's ruff rules (pyproject.toml), or a clear failure."""
    ruff = Path(sys.executable).parent / "ruff"
    found = subprocess.run([str(ruff), "check", "--quiet", "--config", str(plugins.ROOT / "pyproject.toml"), str(path)], capture_output=True, text=True)
    if found.returncode:
        raise ValueError(f"{path.name} fails ruff: {(found.stdout + found.stderr).strip()[:2000]}")


def proven(path: Path, expected: Any, with_files: bool, spared: list[Any] = ()) -> None:
    """The verifier file follows the rule and passes ruff, accepts EXPECTED and rejects every copy with one
    value changed, except those in ``spared`` (copies the plugin's verifier accepts, for a check by the task's rules)."""
    linted(path)
    verifier = plugins.load_verifier(path)

    def correct(answer: Any) -> bool:
        with tempfile.TemporaryDirectory() as scratch:
            written_expected(Path(scratch), answer, with_files)
            return plugins.run_check(verifier, Path(scratch))["correct"]

    if not correct(expected if expected is not None else {"refused": "it cannot be done"}):
        raise ValueError(f"{path} rejects EXPECTED")
    for changed in mutations(expected):
        if changed not in spared and correct(changed):
            raise ValueError(f"{path} accepts an answer with one value changed: {json.dumps(changed)[:200]}")


def move(
    config: MakeCasesConfig, client: OpenAI, plugin: str, given: list[tuple[dict[str, Any], dict[str, str]] | None] | None = None,
    variants: list[list[tuple[dict[str, Any], dict[str, str]]]] | None = None, ready: Path | None = None,
) -> None:
    """Make tasks/<plugin>/ from submissions/<plugin>/ and its kept cases: skill/, use-cases/ and verifiers/,
    each verifier proven; then cases/<plugin>.json is removed. Nothing is written unless all of it is made.
    ``given`` holds, by case, an answer and its files already proven when the case was made (or None), and
    ``variants`` other answers with their files as correct (a receipt under another run id)."""
    folder = plugins.TASKS / plugin
    if folder.exists():
        if any(path.is_file() and "__pycache__" not in path.parts for path in folder.rglob("*")):
            raise FileExistsError(f"tasks/{plugin}/ exists already")
        shutil.rmtree(folder)  # byte code left by a task set aside, and nothing else
    if not cases_file(plugin).is_file():
        raise FileNotFoundError(f"{plugin} has no cases/{plugin}.json to make its task from")
    cases = load_output(str(cases_file(plugin)), Cases)
    if cases.bug is not None:
        raise ValueError(f"{plugin} has no cases to make a task of: {cases.bug}")
    with nullcontext(ready) if ready is not None else plugins.prepared_plugin(plugin, config.sync_timeout) as root:
        manifest = plugins.load_manifest(root)
        task = manifest.task(cases.task)
        tool = served_reference(manifest, task, config.timeout)
        general, banned = general_values(manifest, task), plugin_names(manifest)
        properties = output_schema(task.output_type)["properties"]
        pinned = tool is not None and answered(manifest, task, tool)
        source = None if pinned else source_text(root, config)
        # The case's inputs are in every workspace from here on: pinning, proposing and judging alike.
        plugins.CASE_TIMES.set({})
        plugins.CASE_ENV.set(None)
        inputs = case_inputs(manifest, root, inputs_spec(cases.context), config.timeout) if inputs_spec(cases.context) else {}
        plugins.CASE_FILES.set(inputs)
        if stored_calls(cases.context)[0]:
            # The data calls made again: what they log in a hidden folder ships with the case's inputs.
            data_session(manifest, task, stored_calls(cases.context)[0], config.timeout)
            inputs = plugins.CASE_FILES.get()
        plugins.INPUTS_BY.set(task.reference if any(entry.get("tool") == task.reference for entry in inputs_spec(cases.context) or []) else None)
        found, fields, orders, fixed, turned, downloaded, volatile = [], None, {}, set(), set(), set(), set()
        for index, case_id in enumerate(cases.ids()):
            arguments, refusal = cases.case(case_id)
            reference, _ = asyncio.run(pin(manifest, tool, arguments, refusal, config.timeout))
            data = case_data(manifest, task, arguments, cases.context, config.timeout)
            data = {key: value for key, value in data.items() if key not in handles(data, banned)}
            full, files, others = None, {}, []
            fetched: list[str] = []
            if refusal is None:
                if given and given[index] is not None:
                    full, files = given[index][:2]
                    # The files the case's runs wrote (a tool's download), not the model.
                    fetched = list(given[index][3]) if len(given[index]) > 3 else []
                    volatile |= set(given[index][4]) if len(given[index]) > 4 else set()
                    # The reference the answer was proven against when the case was made (its files may postdate it).
                    reference = given[index][2] if len(given[index]) > 2 and given[index][2] is not None else reference
                    others = []
                elif pinned:
                    full = {key: value for key, value in reference.items() if key in properties}
                    # The plugin's own verifier must accept the reference answer as the agent's, as when the case was kept.
                    with tempfile.TemporaryDirectory() as scratch:
                        verdict = verify_task(manifest, task.id, arguments, full, reference, plugins.seeded(Path(scratch)))
                    if not verdict["valid"]:
                        # It may read files the reference writes: they join EXPECTED, if it then accepts.
                        files = placed_files(manifest, task, arguments, reference) or reference_files(manifest, task, tool, arguments, reference, config.timeout)
                        if not files or not plugin_accepts(manifest, task, arguments, reference, full, files):
                            raise ValueError(f"{plugin} case {case_id}: the plugin's verifier rejects the reference answer: {verdict['message']}")
                else:
                    # No tool gives the task's output: the model proposes it, and the plugin's verifier must accept it.
                    full, files, others = proposed_answer(config, client, manifest, task, arguments, reference, cases.context, data, source)
                if fields is None:
                    fields = [key for key in properties if key not in handles(full, banned)]
                    # A field the student's verifier accepts with any one value changed is not judged: it leaves
                    # EXPECTED and the skill, so check never demands what the student's verifier ignores.
                    unjudged = [name for name in fields if unjudged_field(manifest, task, arguments, reference, full, files, name)]
                    if unjudged and len(unjudged) < len(fields):
                        print(f"{plugin}: fields the student's verifier does not judge, left out: {unjudged}", flush=True)
                        fields = [name for name in fields if name not in unjudged]
                if pinned or (given and given[index] is not None):
                    others = pinned_others(config, client, task, cases.context, data, {key: full[key] for key in fields}, files)
                others += (variants or [[]] * (index + 1))[index] if variants and index < len(variants) else []
                free, not_free, reversible = free_orders(manifest, task, arguments, full, files, reference, fields)
                turned |= reversible
                if clash := sorted(name for name, key in free.items() if orders.get(name, key) != key):
                    raise ValueError(f"{plugin}: the lists {clash} are named by different fields in different cases, so no one order fits every case")
                orders |= free
                fixed |= not_free
            found.append((arguments, reference, data, full, files, others))
            downloaded |= set(fetched)
        if clash := sorted(fixed & set(orders)):
            raise ValueError(f"{plugin}: the plugin's verifier ignores the order of {clash} in one case and not in another")
        with_files = any(files for *_, files, _ in found)
        BLOBS.set({hashlib.sha256(file_bytes(content)).hexdigest(): file_bytes(content) for *_, files, _ in found for content in files.values() if content.startswith(BINARY)})
        # What the skill may say: the words of the task's instructions and of the cases' rules (the context before
        # its data) that are no value of a case's data, and the paths of the files the agent writes.
        rules, reference_data, resource_names = context_parts(cases.context)
        times = plugins.CASE_TIMES.get()
        resources = dict(resource_file(root, name) for name in resource_names)
        shipped = {name: resource_file(root, name)[0] for name in resource_names}
        if len(resources) != len(resource_names) or "SKILL.md" in resources:
            raise ValueError(f"{plugin}: two resources export to one file name, or one is named SKILL.md: {resource_names}")
        values = {str(value) for _, _, data, *_ in found for value in leaves(data)}
        words = set(re.findall(r"[\w.-]+", task.instructions)) | (set(re.findall(r"[\w.-]+", rules)) - values)
        paths = set().union(*(files for *_, files, _ in found))
        named_as = skill_name(task, plugin)
        tools = {tool.name for tool in manifest.tools}
        # An ordinary word may be written, even one that names a file or a one-word tool (validation, compute),
        # when the task's own description or rules use it; a tool name with _ or - never.
        prose = set(re.findall(r"[\w.-]+", f"{task.description}\n{rules}"))
        banned -= (words - tools) | {name for name in tools & prose if re.fullmatch(r"[a-z]+", name)}
        made, forbidden, data_fields, example = [], set(), set(), {}
        for number, (arguments, reference, data, full, files, others) in enumerate(found, 1):
            expected, check = None, None
            if full is not None:
                full = canonical(full, orders)
                if not plugin_accepts(manifest, task, arguments, reference, full, files):
                    raise ValueError(f"{plugin} case {number:03d}: the plugin's verifier rejects the answer with its lists in canonical order")
                # A file the student's verifier accepts with any one value changed is not judged: it leaves EXPECTED.
                ignored = [name for name in files if all(plugin_accepts(manifest, task, arguments, reference, full, files | copy, mutated=True) for copy in file_copies({name: files[name]}))]
                # A file whose content it ignores but whose absence it rejects must exist: kept, judged by the task's rules.
                present = [name for name in ignored if not plugin_accepts(manifest, task, arguments, reference, full, {key: value for key, value in files.items() if key != name}, mutated=True)]
                ignored = [name for name in ignored if name not in present]
                if ignored:
                    print(f"{plugin} case {number:03d}: files the student's verifier does not judge, left out: {ignored}", flush=True)
                    files = {name: content for name, content in files.items() if name not in ignored}
                expected = {key: full[key] for key in fields}
                extra = {key: full[key] for key in full if key not in fields}
                # Several correct answers: another answer the plugin's verifier accepts that is not EXPECTED in canonical form.
                schema = output_schema(task.output_type)

                def form(answer: dict[str, Any], files: dict[str, str]) -> Any:
                    """An answer as its verifier sees it: the answer, or for a files verifier each file's content."""
                    return {"answer.json": answer, **file_contents(files)} if with_files else answer

                pairs = [(answer, files if own is None else own) for answer, own in others]
                pairs = [(answer, own) for answer, own in pairs if (canonical(answer, orders), own) != (expected, files)]
                for name in present:
                    # Any content is as correct (the student's verifier ignores it), and leaving the file out is wrong.
                    pairs += [(expected, files | copy) for copy in [next(file_copies({name: files[name]}), None)] if copy is not None]
                    pairs += [(expected, {key: value for key, value in files.items() if key != name})]
                pairs = [readdressed(expected, answer, own) for answer, own in pairs]
                pairs += [(answer, files) for answer in tolerant_copies(expected) + enum_swaps(expected, schema)]
                pairs += [(expected | {name: expected[name][::-1]}, files) for name in sorted(turned) if isinstance(expected.get(name), list)]
                judged = [(form(expected, files), True)] + [(form(answer, own), plugin_accepts(manifest, task, arguments, reference, answer | extra, own)) for answer, own in pairs]
                # Code the agent writes (not given by the case) is correct in many forms: check holds the task's logic.
                # A run-id-like token (12+ hex digits) in the answer or its files' paths that the case does not give, and
                # that the student's verifier accepts swapped for another, is the agent's own choice: volatile.
                case_text = json.dumps(data, ensure_ascii=False) + "".join(plugins.CASE_FILES.get())
                tokens = {token for text in [*(leaf for leaf in leaves(full) if isinstance(leaf, str)), *files] for token in re.findall(r"\b[0-9a-f]{12,}\b", text) if token not in case_text}
                for token in sorted(tokens):
                    # Free (any value works, like a run id) when the student's verifier accepts it swapped for another; else fixed.
                    other = ("f" if token[0] != "f" else "e") * len(token)
                    swapped_full, swapped_files = swapped(full, {token: other}), swapped(files, {token: other})
                    if plugin_accepts(manifest, task, arguments, reference, swapped_full, swapped_files, mutated=True):
                        volatile.add(token)
                written_code = [text for text in leaves(expected) if isinstance(text, str) and CODE.match(text) and ("\n" in text.strip() or re.match(r"\s*((?i:select|with|insert|update|delete)\s|\w+\s*=\s*lambda\b)", text)) and text not in json.dumps(data, ensure_ascii=False)]
                # A run id or digest that differs each making is no one answer: check holds the task's logic.
                if written_code and not any(accepted for _, accepted in judged[1:]) and exact_code(manifest, task, arguments, reference, expected, extra, files, written_code):
                    written_code = []  # one text only is correct: an ordinary value, checked by equality
                if written_code and not any(accepted for _, accepted in judged[1:]):
                    # Code the student's verifier accepts in other forms: check must be proven to accept other correct code too.
                    raise ValueError(f"{plugin} case {number:03d}: its answer is code, and no other implementation the student's verifier accepts was found, so no check can be proven to accept correct code other than EXPECTED's")
                if written_code or volatile or any(accepted for _, accepted in judged[1:]):
                    # Several correct answers: check holds the task's logic, proven to agree with the student's verifier.
                    for wrong in mutations(form(expected, files)):
                        answer, own = (wrong["answer.json"], {name: file_text(name, content) for name, content in wrong.items() if name != "answer.json"}) if with_files else (wrong, files)
                        try:
                            build_output(answer | extra, task.output_type)
                            accepted = plugin_accepts(manifest, task, arguments, reference, answer | extra, own, mutated=True)
                        except (TypeError, ValueError):
                            accepted = False
                        judged.append((wrong, accepted))
                    check = (judged, [wrong for wrong, accepted in judged if accepted])
                if with_files:
                    expected = form(expected, files)
                example = example or files
            forbidden |= (leaves(expected or {}) | leaves(data)) - general - words - paths
            data_fields |= field_names(data)
            made.append((f"{number:03d}", expected, data, check))
        fields = fields or list(properties)
        file_keys = set().union(*(json_keys(value) for name, value in file_contents(example).items() if name.endswith((".json", ".jsonl")) and not isinstance(value, str)))
        # Required terms come from the task's instructions only: a case's rules may name its own facts.
        # Constants of the task's rules an answer uses (a status code, a fixed label, a threshold) are stated by the
        # skill, never scrubbed: any word or number of the task's instructions, and a lowercase word or a small whole
        # number of the case's rules (a case's own facts there, such as a city, are capitalized or longer numbers).
        vocabulary = set(re.findall(r"[\w.-]+", task.instructions)) | {word for word in re.findall(r"[\w.-]+", rules) if re.fullmatch(r"[a-z][a-z_]*|\d{1,4}", word)}
        terms = {str(value) for _, expected, _, _ in made for value in leaves(expected or {}) if not isinstance(value, bool) and str(value) in vocabulary and len(str(value)) > 1}
        terms -= {str(value) for value in general} | paths
        forbidden = {value for value in forbidden if str(value) not in terms}
        terms -= {str(value) for _, _, data, _ in made for value in leaves(data)}
        # A text of four words or more that EXPECTED holds is written verbatim by the agent: unless the case's data
        # holds it, the task's instructions or rules must state it, and then the skill must give it.
        stated = f"{task.instructions}\n{rules}"
        stored = stored_text(root)
        for number, expected, data, check in made:
            given = "\n".join([*(str(value) for value in leaves(data)), *(content.decode("utf-8", "replace") for content in inputs.values())])
            for text in sorted(value for value in leaves(expected or {}) if isinstance(value, str) and len(value.split()) >= 4 and value not in given):
                if manifest.hosts and with_files and isinstance(expected, dict) and any(text == content for name, content in expected.items() if name in downloaded):
                    continue  # a file a tool downloaded from a host the task declares, which the agent downloads too
                if derived(text, given):
                    continue  # computed from the case's own words (a repaired record)
                if structured(text):
                    # JSON text (a receipt, a hashed record): built by rules, so the skill names every key and says how each is derived.
                    terms |= set().union(*(json_keys(json.loads(line)) for line in text.splitlines() if line.strip())) if "\n" in text.strip() else json_keys(json.loads(text))
                    continue
                if check is None and text not in stated and text in stored:
                    raise ValueError(f"{plugin} case {number}: EXPECTED holds the text {text!r}, which the plugin's data files hold and neither the case's data nor the task's rules give, so no agent can be expected to write it")
                if text in stated and not CODE.match(text):
                    terms.add(text)
                    forbidden.discard(text)
        decline = any(expected is None for _, expected, _, _ in made)
        # A field's description never shows an answer's value (an enum's options are shown anyway).
        hidden = {str(value) for _, expected, _, _ in made for value in leaves(expected or {}) if len(str(value)) > 1} - {str(value) for value in general}
        source = rule_source(root, manifest, task, tool, [arguments for arguments, _, _, full, *_ in found if full is not None], config.timeout) if pinned else ""
        # A negative constant of the task's code an answer uses (-1 for "none") is a sentinel the skill states exactly.
        code = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in sorted((root / "src").rglob("*.py")))
        terms |= {str(value) for _, expected, _, _ in made for value in leaves(expected or {}) if isinstance(value, int) and not isinstance(value, bool) and value < 0 and re.search(rf"(?<![\w.]){value}(?![\w.])", code)}
        description, body = skill_body(config, client, task, rules, fields, orders, example, terms, decline, forbidden, banned, data_fields - file_keys, tools, hidden, resources, named_as, source)
        if resources:
            body += "\n\n## Resource files\n\nThis skill's folder holds these files beside this SKILL.md, the task's own data, the same for every case; read them from there:\n\n" + "\n".join(
                f"- `{name}`" for name in sorted(resources)
            )
        if reference_data:
            body += "\n\n## Reference data\n\nThe task's own data, the same for every case; use these values exactly:\n\n" + "\n\n".join(
                f"`{name.rsplit('/', 1)[-1]}`:\n\n```\n{content.strip()}\n```" for name, content in re.findall(r"^=== (.+?) ===\n(.*?)(?=^=== |\Z)", reference_data, re.M | re.S)
            )
        # When the answer is code the agent writes, no skill resource may hold code (implementations hand it the answer).
        if any(isinstance(text, str) and CODE.match(text) for _, expected, *_ in made for text in leaves(expected or {})):
            if coded := sorted(name for name, content in resources.items() if CODE_TEXT.search(content)):
                raise ValueError(f"{plugin}: the skill resource {coded[0]} holds code, and the answer is code the agent writes: no resource may hand it implementations")
        skill = plugins.skill_text(task, description, body, fields, orders, sorted(banned | hidden), decline, named_as)
        skill = reshaped(skill, output_schema(task.output_type), set().union(*(path_fields(expected) for _, expected, *_ in made)))
        verifier_source = "\n".join(f"=== {path.relative_to(root)} ===\n{path.read_text(encoding='utf-8')}" for path in sorted((root / "verifier").rglob("*.py")))
        made = [
            (
                number,
                expected,
                case_prompt(config, client, task, data, rules, skill, expected or {}, general | paths, banned, [name for name in (expected or {}) if with_files and name != "answer.json" and check is None], named_as, shipped, tools, volatile),
                None if check is None else (rules_check(config, client, task, number, plugin, verifier_source, rules, data, expected, check[0], with_files, resources, named_as), check[1]),
            )
            for number, expected, data, check in made
        ]
    with tempfile.TemporaryDirectory(prefix=f"task-{plugin}-") as scratch:
        draft = Path(scratch) / plugin
        (draft / "skill" / named_as).mkdir(parents=True)
        (draft / "skill" / named_as / "SKILL.md").write_text(skill, encoding="utf-8")
        for name, content in resources.items():
            (draft / "skill" / named_as / name).write_text(content, encoding="utf-8")
        for sub in ("use-cases", "verifiers"):
            (draft / sub).mkdir()
        for number, expected, prompt, check in made:
            verifier = draft / "verifiers" / f"verifier_{number}.py"
            template = VERIFIER_FILES if with_files and expected is not None else VERIFIER
            source = check[0] if check else template.format(id=number, plugin=plugin, expected=pprint.pformat(expected, width=110, sort_dicts=False))
            verifier.write_text(source, encoding="utf-8")
            proven(verifier, expected, with_files and expected is not None, check[1] if check else [])
            case = {"prompt": prompt, "verifier": f"verifiers/verifier_{number}.py"}
            if manifest.hosts and not stored_calls(cases.context)[0] and not inputs:
                # A live task, whose agent must fetch what the case does not give: the hosts the plugin reaches,
                # and nothing else. A case whose data is in its prompt gets none (it would re-query, drifted).
                case["hosts"] = sorted(manifest.hosts)
            for name, content in inputs.items():
                (draft / "use-cases" / "files" / number / name).parent.mkdir(parents=True, exist_ok=True)
                (draft / "use-cases" / "files" / number / name).write_bytes(content)
            if inputs:
                case["files"] = {name: f"use-cases/files/{number}/{name}" for name in sorted(inputs)}
                # Their modification times, which a run applies when it copies them in.
                (draft / "use-cases" / "files" / f"{number}.mtimes.json").write_text(json.dumps({name: times[name] for name in sorted(times)}, indent=2) + "\n", encoding="utf-8")
                if plugins.CASE_ENV.get() is not None:
                    # The case's prepared environment, which a run builds offline before the agent starts.
                    (draft / "use-cases" / "files" / f"{number}.env.json").write_text(json.dumps({"project": plugins.CASE_ENV.get()}) + "\n", encoding="utf-8")
            (draft / "use-cases" / f"{number}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        shutil.copytree(draft, folder)
    # Every file of the task must be tracked by git: one a .gitignore pattern hides (an input *.log) would be lost.
    written = [path.relative_to(plugins.ROOT).as_posix() for path in sorted(folder.rglob("*")) if path.is_file() and "__pycache__" not in path.parts]
    hidden = subprocess.run(["git", "check-ignore", "--stdin"], cwd=plugins.ROOT, input="\n".join(written), capture_output=True, text=True).stdout.split()
    if hidden:
        shutil.rmtree(folder)
        raise ValueError(f"{plugin}: git ignores files of its task, which would never be committed: {hidden[:5]}; fix .gitignore")
    cases_file(plugin).unlink()
    print(f"{plugin}: made tasks/{plugin}/, {len(made)} use case(s), each verifier standalone and proven on EXPECTED", flush=True)


def skill_name(task, plugin: str) -> str:
    """The skill's name: the task's id, or, when that is the plugin's name, the first words of the job (the
    task's description) as a slug."""
    if task.id != plugin:
        return task.id
    words = re.findall(r"[a-z0-9]+", task.description.lower())
    name = "-".join(words[:4])
    if not name or name == plugin:
        raise ValueError(f"{plugin}: its task is named after it, and its description gives no other name for the skill")
    return name


def remake(config: MakeCasesConfig, client: OpenAI, spend: Spend, plugin: str) -> None:
    """A plugin made again under these rules: a fresh case (make_case, ignoring its cases file: a bug or kept
    cases), then its task (move). When either cannot be made, the cases file gets the new reason."""
    _, version, task_id = plugin_row(plugins.SUBMISSIONS / plugin)
    # The plugin is readied once, for its case and its task.
    try:
        with plugins.prepared_plugin(plugin, config.sync_timeout) as ready:
            record = make_case(config, client, spend, plugin, version, task_id, ready)
            if "file" not in record:
                raise ValueError(f"no fresh case: {record['reason']}")
            try:
                if "tool_runs" in record:
                    TOOL_RUNS.set((record["tool_runs"], record["answer"][0], config.timeout, record["tool_records"]))
                move(config, client, plugin, [record.get("answer")], [record.get("variants", [])], ready)
            except Exception as failure:  # any failure of the task is the plugin's new bug
                enter_bug(plugin, task_id, version, f"a fresh case was kept, but its task could not be made: {type(failure).__name__}: {failure}")
                raise
    except subprocess.SubprocessError as failure:
        enter_bug(plugin, task_id, version, f"the plugin could not be readied: {type(failure).__name__}: {str(failure)[-300:]}")
        raise


PATH_PLACEHOLDER = "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"


def path_fields(expected: Any) -> set[str]:
    """The answer's fields that hold the path of a file the agent writes (a files verifier's EXPECTED)."""
    if not isinstance(expected, dict) or not isinstance(expected.get("answer.json"), dict):
        return set()
    return {key for key, value in expected["answer.json"].items() if isinstance(value, str) and value in expected and value != "answer.json"}


def reshaped(text: str, schema: dict[str, Any], paths: set[str] = frozenset()) -> str:
    """A SKILL.md with its answer shape re-rendered from the output's JSON ``schema`` (each placeholder kept,
    a number's, a boolean's or a nullable value's written without quotes, with its type first) and every
    other file's "in the current directory" made "in your working directory (the folder you were started in)";
    the answer.json clause is left to benchmark/answer_location.py."""
    # The answer.json clause is benchmark/answer_location.py's (plugins.ANSWER_LOCATION); any other file's location is said plainly.
    text = text.replace("Write `answer.json` in your working directory (the folder you were started in)", plugins.ANSWER_LOCATION)  # an interim wording
    text = re.sub(r"(?<!Write `answer\.json` )in the current directory", "in your working directory (the folder you were started in)", text)
    # Where a file goes is said one way: relative to the agent's working directory.
    text = re.sub(r"relative to the (plugin |current )?(workspace|directory)", "relative to your working directory", text)
    text = re.sub(r"in the (current |plugin )?workspace\b", "in your working directory", text)
    text = text.replace("each `<...>` replaced by its value.", "each `<...>` replaced by its value (a number, true or false, or null written without quotes).")
    match = re.search(r"(## Your answer\n.*?```json\n)(.*?)(\n```)", text, re.S)
    if match is None:
        raise ValueError("the skill has no answer shape under ## Your answer")
    # A shape already re-rendered has bare placeholders: quoted again, it reads as JSON.
    # Only a bare placeholder that is a whole value (after "key": or alone on a list's line) is quoted again.
    shape = json.loads(re.sub(r'(?m)(^\s*|: )<([^"\n]*)>(?=,?$)', r'\1"<\2>"', match.group(2)))

    def render(value: Any, entry: dict[str, Any]) -> Any:
        nullable = any(option.get("type") == "null" for option in entry.get("anyOf", []))
        entry = next((option for option in entry.get("anyOf", []) if option.get("type") != "null"), entry)
        if isinstance(value, dict):
            properties = entry.get("properties", {})
            if not properties and isinstance(entry.get("additionalProperties"), dict):
                return {key: render(item, entry["additionalProperties"]) for key, item in value.items()}  # a map: each value by its schema
            return {key: render(item, properties.get(key, {})) if key in properties else item for key, item in value.items()}
        if isinstance(value, list):
            return [render(item, entry.get("items", {})) for item in value]
        if isinstance(value, str) and value.startswith("<") and value.endswith(">") and "enum" not in entry:
            what = re.sub(r"^(a whole number|a number|true or false|text)( or null)?(, not text)?: ", "", value[1:-1])
            what = re.sub(r", or null$", "", what)
            return plugins.placeholder(entry.get("type"), what, nullable)
        return value

    # A field holding the path of a file the agent writes reads as a relative path, never a case's value.
    shape = {key: PATH_PLACEHOLDER if key in paths else value for key, value in shape.items()} if isinstance(shape, dict) else shape
    rendered = plugins.unquoted(json.dumps(render(shape, schema), indent=2, ensure_ascii=False))
    return text[: match.start(2)] + rendered + text[match.end(2):]


def reshape_all() -> None:
    """Re-render every made task's skill (reshaped), from its plugin's contract: the benchmarked task's output."""
    for folder in sorted(path for path in plugins.TASKS.iterdir() if path.is_dir() and any(path.glob("use-cases/*.json"))):
        manifest = plugins.load_manifest(plugins.SUBMISSIONS / folder.name)
        _, _, task_id = plugin_row(plugins.SUBMISSIONS / folder.name)
        schema = output_schema(manifest.task(task_id).output_type)
        paths = set().union(*(path_fields(plugins.load_verifier(folder / case.verifier).EXPECTED) for case in plugins.use_cases(folder.name)))
        for path in folder.glob("skill/*/SKILL.md"):
            before = path.read_text(encoding="utf-8")
            if "## Your answer\n" not in before:
                print(f"{folder.name}: written by hand (no ## Your answer), left as it is", flush=True)
                continue
            after = reshaped(before, schema, paths)
            if after != before:
                path.write_text(after, encoding="utf-8")
                print(f"{folder.name}: answer shape re-rendered", flush=True)


def plugin_row(folder: Path) -> tuple[str, str, str]:
    """One plugin of submissions/: its name, its version, and the task it is benchmarked by (empty when it has none)."""
    manifest = yaml.safe_load((folder / plugins.MANIFEST).read_text(encoding="utf-8"))
    keys = [key for key in manifest if key.split(" ")[0] == "tasks"]
    tasks = list(((manifest[keys[0]] if keys else None) or {}).items())

    def rank(n: int) -> tuple[int, int]:
        runner, reference = tasks[n][1].get("runner"), tasks[n][1].get("reference")
        return (0 if runner == "agent" and reference is not None else 1 if runner == "decide" else 2 if runner == "agent" else 3, n)

    eligible = sorted((n for n, (_, task) in enumerate(tasks) if task.get("runner") in ("agent", "decide", "tool")), key=rank)
    return folder.name, str(manifest["version"]), tasks[eligible[0]][0] if eligible else ""


def main(config: MakeCasesConfig) -> int:
    if config.reshape:
        reshape_all()
        return 0
    rows = [plugin_row(folder) for folder in sorted(plugins.SUBMISSIONS.iterdir()) if folder.is_dir()]
    benchmarked = {plugin: task for plugin, _, task in rows if task}
    versions = {plugin: version for plugin, version, _ in rows}
    files = {plugin: load_output(str(cases_file(plugin)), Cases) for plugin in versions if cases_file(plugin).is_file()}
    buggy = {plugin for plugin, cases in files.items() if cases.bug is not None}
    existing = {plugin: cases for plugin, cases in files.items() if cases.bug is None}
    for plugin, cases in files.items():
        if cases.plugin != plugin:
            raise RuntimeError(f"{cases_file(plugin)} holds {cases.plugin}'s cases")
    for plugin, cases in existing.items():
        if cases.task != benchmarked.get(plugin):
            raise RuntimeError(f"{cases_file(plugin)} holds {cases.task}, not {plugin}'s benchmarked task {benchmarked.get(plugin)}")
    unchecked = sorted(plugin for plugin, cases in existing.items() if config.recheck or cases.version != versions[plugin])
    print(f"{len(existing)} cases files; {len(unchecked)} to check for needing the plugin's tools", flush=True)
    if unchecked:
        plugins.isolate()

    def check(plugin: str) -> str | None:
        needs = check_existing(config, existing[plugin])
        if needs is None or needs == UNCHECKABLE:
            existing[plugin].version = versions[plugin]
            write_output(str(cases_file(plugin)), existing[plugin])
            print(f"{plugin}: {needs or 'checked'}", flush=True)
        else:
            enter_bug(plugin, benchmarked[plugin], versions[plugin], needs)
        return needs

    with ThreadPoolExecutor(max_workers=config.workers) as pool:
        verdicts = dict(zip(unchecked, pool.map(check, unchecked)))
    for plugin, needs in verdicts.items():
        if needs not in (None, UNCHECKABLE):
            del existing[plugin]
            buggy.add(plugin)
    # A made task keeps its cases in use-cases/: each verifier file must hold EXPECTED and check(workspace).
    # A made task holds use-cases/*.json; a folder of leftovers only (verifiers/__pycache__) is none.
    made_tasks = sorted(folder.name for folder in plugins.TASKS.iterdir() if folder.is_dir() and any(folder.glob("use-cases/*.json")))
    broken = {}
    for plugin in made_tasks:
        if plugin in files and files[plugin].bug is not None:  # a kept cases file beside a task is a move another run is finishing
            raise RuntimeError(f"{plugin} has both tasks/{plugin}/ and {cases_file(plugin)}: a made task holds no bug entry")
        try:
            for case in plugins.use_cases(plugin):
                plugins.load_verifier(plugins.TASKS / plugin / case.verifier)
        except ValueError as failure:
            broken[plugin] = str(failure)
            print(f"{plugin}: a task that breaks the rule: {failure}", flush=True)
            continue
        print(f"{plugin}: a task, {len(plugins.use_cases(plugin))} use case(s), each verifier following the rule", flush=True)
    todo = [(p, t) for p, t in benchmarked.items() if p not in files and p not in made_tasks and (config.only is None or p in config.only)]
    print(
        f"{len(rows)} plugins; {len(benchmarked)} with a task to benchmark, {len(rows) - len(benchmarked)} without;"
        f" {len(existing)} have cases files, {len(buggy)} are entered as having a bug; {len(todo)} to make",
        flush=True,
    )
    records = []
    if todo:
        if not os.environ.get("OPENROUTER_API_KEY"):
            raise RuntimeError("OPENROUTER_API_KEY is not set: run through run.sh, which loads .env")
        plugins.isolate()
        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], timeout=config.read_timeout, max_retries=2)
        spend = Spend(config)
        with ThreadPoolExecutor(max_workers=config.workers) as pool:
            records = list(pool.map(lambda item: make_case(config, client, spend, item[0], versions[item[0]], item[1]), todo))
        made = sum("file" in record for record in records)
        print(f"tried {len(records)} · made {made} · {spend.input_tokens:,} in / {spend.output_tokens:,} out · ${spend.cost:.4f}")
    failed = {}
    for name, plugins_to_make in (("move", config.move), ("remake", config.remake)):
        if not plugins_to_make:
            continue
        if not os.environ.get("OPENROUTER_API_KEY"):
            raise RuntimeError("OPENROUTER_API_KEY is not set: run through run.sh, which loads .env")
        plugins.isolate()
        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], timeout=config.read_timeout, max_retries=2)
        spend = Spend(config)

        def made(plugin: str) -> str | None:
            """Why the plugin's task could not be made, or None once it is."""
            try:
                move(config, client, plugin) if name == "move" else remake(config, client, spend, plugin)
                return None
            except Exception as failure:  # one task's failure is reported, and the others still made
                print(f"{plugin}: no task made: {type(failure).__name__}: {failure}", flush=True)
                return f"{type(failure).__name__}: {failure}"

        with ThreadPoolExecutor(max_workers=config.workers) as pool:
            failures = {plugin: why for plugin, why in zip(plugins_to_make, pool.map(made, plugins_to_make)) if why is not None}
        failed |= failures
        print(f"{name}: made {len(plugins_to_make) - len(failures)} of {len(plugins_to_make)} tasks" + "".join(f"\n  {plugin}: {why[:500]}" for plugin, why in failures.items()), flush=True)
    needs_tools = [plugin for plugin, needs in verdicts.items() if needs not in (None, UNCHECKABLE)]
    print(f"checked {len(unchecked)} existing cases files · {len(needs_tools)} need the plugin's tools: {needs_tools}")
    if broken:
        print(f"{len(broken)} made tasks break the rule: {sorted(broken)}")
    return 1 if broken or failed else 0


if __name__ == "__main__":
    sys.exit(main(load_config(MakeCasesConfig, [str(HERE / "make_cases.yaml"), *sys.argv[1:]])))
