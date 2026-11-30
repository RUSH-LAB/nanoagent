"""Make the benchmark's cases, one per plugin: tasks/<plugin>/cases.json.

    ./run.sh make_cases                          # check the cases files, make the missing ones
    ./run.sh make_cases 'only=[bill-split]'

A plugin is benchmarked by one task: its first agent task whose reference tool is set, else its first
decide task, else its first agent task without a reference, else its first tool task. For every plugin
with no cases.json, a model proposes one input to answer
and the `context` a coding agent without the plugin's tools needs; code decides whether it is kept.

The model sees the task's manifest entry, schemas, instructions, README and the plugin's source. Its
proposal is kept only when the input builds as the task's input type and, for a task a tool pins, that
tool answers it, pinned exactly as run.py pins it. For an agent task no tool pins, the model also
proposes an answer, kept only when the plugin's verifier accepts it and rejects a copy of it code made
wrong. The model may also name calls to the task's data tools (its tools, other than its reference, that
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
plugin that cannot be readied, gets a cases.json with its bug instead, and is never tried again.

A task whose verifier, when it checks the task's output, reads a file in the workspace of a plugin
whose tools may write there, needs the plugin's tools: it is entered as having a bug (RECEIPT).

A task a tool pins also needs an answer a coding agent can give without the plugin's tools: the
verifier must accept the pinned answer itself, kept to the task's output fields, in a fresh, empty
workspace. When it rejects it, the task is entered as having a bug: it needs the plugin's tools. When
the pinned answer is no task output, the case is kept and listed as not checkable. Every existing
cases file is checked so first, without a model or a harness: one that fails is entered as a bug.
Each cases.json keeps the plugin version it was checked at, and is not checked again at that version
unless `recheck` is set. A case with data is checked by the same rules as a new one.
"""

import ast
import asyncio
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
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
NOT_SOURCE = {"uv.lock", ".env", "LICENSE", "cases.json"}
NEEDS_TOOLS = "needs the plugin's tools: the verifier rejects the reference's own answer in an empty workspace: "
# Why a pinned task is not checked: its reference's output, kept to the task's output fields, is no task output.
UNCHECKABLE = "unchecked: the reference's output is not a task output"
# What a case's context ends with when it carries data tool outputs: then each call as `<tool> <arguments>:`
# and its output on the next line, both JSON.
DATA_HEADING = "The data for this case: each call below, with its arguments, and its output, verbatim JSON."
# The data tools: pure reads, by name prefix (ending in "_") or whole name.
DATA_TOOLS = ("get_", "read_", "list_", "search_", "find_", "probe", "connect", "exact_lookup", "bloom_query")
NOT_COVERED = "case data does not cover what the reference uses: "
RECEIPT = "needs the plugin's tools: the verifier checks a file a plugin tool writes: "
# Path methods that read a file or folder.
FILE_READS = {"read_text", "read_bytes", "open", "exists", "is_file", "is_dir", "iterdir", "glob", "rglob", "stat", "lstat"}


class Untraceable(Exception):
    """The plugin's reads cannot be traced."""


class Bug(Exception):
    """A task's bug, found before any proposal; its reason is the message."""


@dataclass
class MakeCasesConfig(Config):
    only: list[str] | None = MISSING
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
    # Told to the model with the outputs of the data calls it named for the first time.
    data_shown: str = MISSING


def cases_file(plugin: str) -> Path:
    return plugins.TASKS / plugin / "cases.json"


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
    parts, total = [], 0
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
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError(f"the reply must be one JSON object with exactly the keys {sorted(keys)}")
    for key in keys - {"context", "calls"}:
        if not isinstance(value[key], dict):
            raise ValueError(f'"{key}" must be a JSON object')
    calls = value["calls"]
    if not isinstance(calls, list) or not all(isinstance(call, dict) and set(call) == {"tool", "arguments"} and isinstance(call["arguments"], dict) for call in calls):
        raise ValueError('"calls" must be a list of objects with exactly the keys "tool" and "arguments" (an object)')
    if not isinstance(value["context"], str) or not value["context"].strip():
        raise ValueError('"context" must be a nonempty string')
    return value | {"context": value["context"].strip()}


def mutations(value: Any) -> Iterator[Any]:
    """Copies of ``value`` each with one leaf made wrong: a number plus one, a string with a suffix, a
    boolean flipped, a nonempty list without its last item."""
    if isinstance(value, bool):
        yield not value
    elif isinstance(value, int | float):
        yield value + 1
    elif isinstance(value, str):
        yield value + " (wrong)"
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


def check_unpinned(manifest, task, arguments: dict[str, Any], answer: dict[str, Any]) -> str:
    """For a task no tool pins: the verifier must accept the proposed answer and reject a wrong copy of it."""
    build_output(answer, task.output_type)
    with tempfile.TemporaryDirectory() as scratch:
        verdict = verify_task(manifest, task.id, arguments, answer, None, Path(scratch))
        if not verdict["valid"]:
            raise ValueError(f"the verifier rejected the proposed answer: {verdict['message']}")
        for wrong in mutations(answer):
            try:
                build_output(wrong, task.output_type)
            except (TypeError, ValueError):
                continue
            verdict = verify_task(manifest, task.id, arguments, wrong, None, Path(scratch))
            if not verdict["valid"]:
                return f"accepted the answer and rejected a wrong copy ({verdict['message']})"
    raise ValueError("the verifier accepted every wrong copy of the proposed answer, so it cannot tell a wrong answer here")


def data_tools(task) -> list[str]:
    """The task's data tools: its tools, other than its reference, that DATA_TOOLS names."""
    return [tool for tool in task.tools if tool != task.reference and any(tool.startswith(name) if name.endswith("_") else tool == name for name in DATA_TOOLS)]


def traced(manifest, task, tool: str, arguments: dict[str, Any], timeout: float, pure: bool) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A call made as the reference is pinned, and what it read (tracer/sitecustomize.py); with ``pure``,
    a call that leaves a file in its workspace is rejected."""
    with tempfile.TemporaryDirectory() as scratch:
        workspace, trace = Path(scratch) / "workspace", Path(scratch) / "trace" / "reads.jsonl"
        workspace.mkdir()
        trace.parent.mkdir()
        trace.touch()
        try:
            output = asyncio.run(plugins.call_tool(manifest, tool, arguments, workspace=workspace, timeout=timeout, trace=(trace, data_tools(task))))
        except (RuntimeError, ValueError) as error:
            raise RuntimeError(f"{tool} could not answer {json.dumps(arguments)}: {error}") from error
        left = sorted(str(path.relative_to(workspace)) for path in workspace.rglob("*"))
        if pure and left:
            raise ValueError(f"{tool} left files in its workspace ({', '.join(left[:5])}), so it is no pure read")
        reads = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
    for read in reads:
        if "untraceable" in read:
            raise Untraceable(read["untraceable"])
    return output, reads


def data_call(manifest, task, call: dict[str, Any], timeout: float) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """The output of one call the model named, and what it read."""
    if call["tool"] not in data_tools(task):
        raise ValueError(f"{call['tool']} is no data tool of {task.id}; its data tools, the pure reads, are {data_tools(task)}")
    build_output(call["arguments"], manifest.tool(call["tool"]).input_type)
    return traced(manifest, task, call["tool"], call["arguments"], timeout, pure=True)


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


def not_covered(
    manifest, task, tool: str, arguments: dict[str, Any], context: str, calls: list[dict[str, Any]], outputs: dict, reads: dict, timeout: float
) -> str | None:
    """What the reference reads, or answers, that the case's data does not cover, or None. Raises Untraceable.

    Each read the reference's call makes must be one a data call made too, or, for a function call, have
    every string of its arguments in what the agent is shown (in the context, input, calls or outputs);
    numbers are taken as worked out. And every string of its answer (the task's output fields), other than
    an enum value of the output schema, that the plugin stores in a data file (a file under src/ other than
    code) must be in the case's data (its input, call arguments and outputs): that catches data the
    reference reads from a loaded object without a call."""
    answer, reference = traced(manifest, task, tool, arguments, timeout, pure=False)
    if data_tools(task) and not reference:
        raise Untraceable(f"{tool} reads nothing that {task.id}'s data tools read")
    made = {(read["read"], read["arguments"]) for call in calls for read in reads[call_key(call)]}
    known = leaves(arguments).union(*(leaves(call["arguments"]) | leaves(outputs[call_key(call)]) for call in calls))
    shown = "\n".join([context, "<workspace>", json.dumps(arguments, ensure_ascii=False), *call_text(calls, outputs)])
    missing = [
        f"{read['read']} {json.dumps(read['values'], ensure_ascii=False)[:200]}" if read["values"] is not None else read["read"]
        for read in reference
        if (read["read"], read["arguments"]) not in made
        and (read["values"] is None or not all(leaf in shown for leaf in leaves(read["values"]) if isinstance(leaf, str)))
    ]
    schema = output_schema(task.output_type)
    strings = {leaf for key, value in answer.items() if key in schema["properties"] for leaf in leaves(value) if isinstance(leaf, str)} - known - enums(schema)
    if strings:
        files = [path for path in (manifest.root / "src").rglob("*") if path.is_file() and path.suffix not in {".py", ".pyc"}]
        stored = "\n".join((gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()).decode("utf-8", "replace") for path in files)
        missing += [f"the answer's {json.dumps(leaf, ensure_ascii=False)[:80]}, which a plugin data file holds" for leaf in sorted(strings) if leaf in stored]
    return f"{len(missing)} things the reference uses that the case's data does not give: {'; '.join(missing[:8])}" if missing else None


def receipt_reads(manifest, task) -> list[str]:
    """Where the verifier's check of ``task`` reads a file in the workspace (verifier/<file>:<line>),
    when the plugin's tools may write there; else []. Follows the workspace argument through the
    verifier's own functions."""
    if plugins.WriteScope.WORKSPACE not in manifest.writes:
        return []
    folder = manifest.root / "verifier"
    trees = {path.relative_to(folder).with_suffix("").as_posix().replace("/", "."): ast.parse(path.read_text(encoding="utf-8")) for path in folder.rglob("*.py")}
    trees = {name.removesuffix(".__init__") if name != "__init__" else "": tree for name, tree in trees.items()}

    def scope(module: str) -> dict[str, tuple[str, str]]:
        """The names a module binds to a verifier function or module: name -> (module, function or "")."""
        names, package = {}, module if module in trees and any(m.startswith(f"{module}.") for m in trees) or module == "" else module.rpartition(".")[0]
        for node in trees[module].body:
            if isinstance(node, ast.FunctionDef):
                names[node.name] = (module, node.name)
            elif isinstance(node, ast.ImportFrom) and node.level:
                base = package
                for _ in range(node.level - 1):
                    base = base.rpartition(".")[0]
                source = ".".join(part for part in (base, node.module or "") if part)
                for alias in node.names:
                    child = ".".join(part for part in (source, alias.name) if part)
                    names[alias.asname or alias.name] = (child, "") if child in trees else (source, alias.name)
        return names

    functions = {(module, node.name): node for module, tree in trees.items() for node in tree.body if isinstance(node, ast.FunctionDef)}
    # From verify_task(task, arguments, output, reference, workspace); TASKS[task] is the entry of its TASKS
    # table, if any, that the contract's Task member (or the task's id) keys.
    members = {
        assign.value.value: target.id
        for node in ast.parse((manifest.root / plugins.CONTRACT).read_text(encoding="utf-8")).body
        if isinstance(node, ast.ClassDef) and node.name == "Task"
        for assign in node.body
        if isinstance(assign, ast.Assign) and isinstance(assign.value, ast.Constant)
        for target in assign.targets
        if isinstance(target, ast.Name)
    }
    tables = [
        node.value
        for node in trees[""].body
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "TASKS" for target in node.targets) and isinstance(node.value, ast.Dict)
    ]
    entry = None
    if tables:
        found = [
            value
            for key, value in zip(tables[0].keys, tables[0].values, strict=True)
            if (isinstance(key, ast.Attribute) and key.attr == members.get(task.id)) or (isinstance(key, ast.Constant) and key.value == task.id)
        ]
        if not found:
            raise ValueError(f"verifier/__init__.py's TASKS names no check for {task.id}")
        entry = found[0]

    def table(expression: ast.expr) -> bool:
        return isinstance(expression, ast.Subscript) and isinstance(expression.value, ast.Name) and expression.value.id == "TASKS" and entry is not None

    def resolve(module: str, expression: ast.expr) -> tuple[str, str] | None:
        names = scope(module)
        if table(expression):
            return resolve("", entry)
        if isinstance(expression, ast.Attribute) and table(expression.value):
            holder = scope("").get(entry.id) if isinstance(entry, ast.Name) else None
            found = (holder[0], expression.attr) if holder and not holder[1] else None
        elif isinstance(expression, ast.Name):
            found = names.get(expression.id)
        elif isinstance(expression, ast.Attribute) and isinstance(expression.value, ast.Name):
            holder = names.get(expression.value.id)
            found = (holder[0], expression.attr) if holder and not holder[1] else None
        else:
            found = None
        return found if found in functions else None

    def mentions(expression: ast.AST, tainted: set[str]) -> bool:
        return any(isinstance(node, ast.Name) and node.id in tainted for node in ast.walk(expression))

    evidence, seen = [], set()

    def visit(target: tuple[str, str], positions: frozenset[int]) -> None:
        if (target, positions) in seen:
            return
        seen.add((target, positions))
        module, name = target
        node = functions[target]
        parameters = [argument.arg for argument in node.args.posonlyargs + node.args.args]
        tainted = {parameters[index] for index in positions if index < len(parameters)}
        grew = True
        while grew:
            grew = False
            for inner in ast.walk(node):
                if isinstance(inner, ast.Assign | ast.AnnAssign | ast.AugAssign | ast.For | ast.withitem | ast.NamedExpr | ast.comprehension):
                    value = getattr(inner, "value", None) or getattr(inner, "iter", None) or getattr(inner, "context_expr", None)
                    targets = getattr(inner, "targets", None) or [getattr(inner, "target", None) or getattr(inner, "optional_vars", None)]
                    if value is not None and mentions(value, tainted):
                        for bound in targets:
                            for leaf in ast.walk(bound) if bound is not None else []:
                                if isinstance(leaf, ast.Name) and leaf.id not in tainted:
                                    tainted.add(leaf.id)
                                    grew = True
        for inner in ast.walk(node):
            if not isinstance(inner, ast.Call):
                continue
            if isinstance(inner.func, ast.Attribute) and inner.func.attr in FILE_READS and mentions(inner.func.value, tainted):
                evidence.append(f"verifier/{module.replace('.', '/') or '__init__'}.py:{inner.lineno}")
            callee = resolve(module, inner.func)
            if callee is not None:
                visit(callee, frozenset(index for index, argument in enumerate(inner.args) if mentions(argument, tainted)))

    if ("", "verify_task") not in functions:
        raise ValueError("verifier/__init__.py defines no verify_task")
    visit(("", "verify_task"), frozenset({4}))
    return sorted(set(evidence))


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
        verdict = verify_task(manifest, task.id, arguments, answer, reference, Path(scratch))
    return None if verdict["valid"] else NEEDS_TOOLS + verdict["message"]


def check_existing(config: MakeCasesConfig, cases: Cases) -> str | None:
    """The first verdict of an existing cases file's cases to answer that is not None, else None."""
    with plugins.prepared_plugin(cases.plugin, config.sync_timeout) as folder:
        manifest = plugins.load_manifest(folder)
        task = manifest.task(cases.task)
        if evidence := receipt_reads(manifest, task):
            return RECEIPT + ", ".join(evidence)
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


def make_case(config: MakeCasesConfig, client: OpenAI, spend: Spend, plugin: str, version: str, task_id: str) -> dict[str, Any]:
    """Propose and check one task's case; write its cases file, with the case kept or the bug."""
    record: dict[str, Any] = {"plugin": plugin, "task": task_id, "attempts": 0}
    path = cases_file(plugin)
    try:
        with plugins.prepared_plugin(plugin, config.sync_timeout) as folder:
            manifest = plugins.load_manifest(folder)
            task = manifest.task(task_id)
            if evidence := receipt_reads(manifest, task):
                raise Bug(RECEIPT + ", ".join(evidence))
            tool = reference_tool(task)
            if tool is None:
                keys, pinning = {"context", "input", "calls", "answer"}, config.unpinned
            else:
                keys, pinning = {"context", "input", "calls"}, config.pinned_by.format(tool=tool, description=manifest.tool(tool).description)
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
                    ),
                },
            ]
            error, outputs, reads = None, {}, {}
            for attempt in range(1, config.attempts + 1):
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
                    build_output(arguments, task.input_type)
                    new = [call for call in value["calls"] if call_key(call) not in outputs]
                    for call in new:
                        try:
                            outputs[call_key(call)], reads[call_key(call)] = data_call(manifest, task, call, config.timeout)
                        except (ValueError, TypeError, RuntimeError, TimeoutError) as failure:
                            raise ValueError(f"the call {call_key(call)} failed: {type(failure).__name__}: {failure}") from failure
                    if new:
                        shown = "\n\n".join(call_text(new, outputs))
                        print(f"{plugin} · {task_id}: proposal {attempt} made {len(new)} data calls", flush=True)
                        messages.append({"role": "user", "content": f"The outputs of your new calls:\n{shown}\n\n{config.data_shown}"})
                        error = f"proposal {attempt} named data calls the model had not seen"
                        continue
                    if tool is not None and (missing := not_covered(manifest, task, tool, arguments, context, value["calls"], outputs, reads, config.timeout)):
                        raise ValueError(NOT_COVERED + missing + ". Add the data calls that give these")
                    if value["calls"]:
                        context = "\n\n".join([context, DATA_HEADING, *call_text(value["calls"], outputs)])
                    if tool is None:
                        record["check"] = check_unpinned(manifest, task, arguments, value["answer"])
                    else:
                        needs = tools_needed(manifest, task, tool, arguments, config.timeout)
                        if needs == UNCHECKABLE:
                            record["check"] = needs
                        elif needs is not None:
                            record["reason"] = needs
                            break
                except (ValueError, TypeError, RuntimeError, TimeoutError) as failure:
                    error = f"{type(failure).__name__}: {failure}"
                    print(f"{plugin} · {task_id}: proposal {attempt} rejected: {error[:300]}", flush=True)
                    messages.append({"role": "user", "content": f"That proposal was rejected:\n{error[:4000]}\n\nPropose again, the same JSON object."})
                    continue
                write_output(str(path), Cases(plugin=plugin, task=task.id, version=version, bug=None, context=context, answer=[arguments], refuse=[]))
                record["file"] = str(path)
                print(f"{plugin} · {task_id}: made {path} on proposal {attempt}", flush=True)
                return record
            else:
                record["reason"] = f"no proposal of {config.attempts} was kept; the last: {error}"
    except Bug as bug:
        record["reason"] = str(bug)
    except Untraceable as why:
        record["reason"] = f"{NOT_COVERED}its reads cannot be traced: {why}"
    except (subprocess.SubprocessError, RuntimeError, ValueError, OSError) as failure:
        record["reason"] = f"the plugin or its task could not be readied: {type(failure).__name__}: {failure}"
    enter_bug(plugin, task_id, version, record["reason"])
    return record


def plugin_row(folder: Path) -> tuple[str, str, str]:
    """One plugin of tasks/: its name, its version, and the task it is benchmarked by (empty when it has none)."""
    manifest = yaml.safe_load((folder / plugins.MANIFEST).read_text(encoding="utf-8"))
    keys = [key for key in manifest if key.split(" ")[0] == "tasks"]
    tasks = list(((manifest[keys[0]] if keys else None) or {}).items())

    def rank(n: int) -> tuple[int, int]:
        runner, reference = tasks[n][1].get("runner"), tasks[n][1].get("reference")
        return (0 if runner == "agent" and reference is not None else 1 if runner == "decide" else 2 if runner == "agent" else 3, n)

    eligible = sorted((n for n, (_, task) in enumerate(tasks) if task.get("runner") in ("agent", "decide", "tool")), key=rank)
    return folder.name, str(manifest["version"]), tasks[eligible[0]][0] if eligible else ""


def main(config: MakeCasesConfig) -> int:
    rows = [plugin_row(folder) for folder in sorted(plugins.TASKS.iterdir()) if folder.is_dir()]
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
    todo = [(p, t) for p, t in benchmarked.items() if p not in files and (config.only is None or p in config.only)]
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
    needs_tools = [plugin for plugin, needs in verdicts.items() if needs not in (None, UNCHECKABLE)]
    print(f"checked {len(unchecked)} existing cases files · {len(needs_tools)} need the plugin's tools: {needs_tools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(load_config(MakeCasesConfig, [str(HERE / "make_cases.yaml"), *sys.argv[1:]])))
