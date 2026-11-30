"""Make the benchmark's cases, one per plugin: cases/<plugin>.json.

    uv run python make_cases.py                  # check the cases files, make the missing ones
    uv run python make_cases.py 'only=[bill-split]'

A plugin is benchmarked by one task: its first agent task whose reference tool is set, else its first
decide task, else its first agent task without a reference, else its first tool task. For every plugin
with neither a cases file nor an entry in cases/plugin_bugs.json, a model proposes one input to answer
and the `context` a coding agent without the plugin's tools needs; code decides whether it is kept.

The model sees the task's manifest entry, schemas, instructions, README and the plugin's source. Its
proposal is kept only when the input builds as the task's input type and, for a task a tool pins, that
tool answers it, pinned exactly as run.py pins it. For an agent task no tool pins, the model also
proposes an answer, kept only when the plugin's verifier accepts it and rejects a copy of it code made
wrong. Otherwise the error goes back to the model, up to `attempts` proposals; a task with none kept, or
a plugin that cannot be readied, is entered in the bugs file with its reason and never tried again.

A task a tool pins also needs an answer a coding agent can give without the plugin's tools: the
verifier must accept the pinned answer itself, kept to the task's output fields, in a fresh, empty
workspace. When it rejects it, the task is entered in the bugs file as needing the plugin's tools. When
the pinned answer is no task output, the case is kept and listed as not checkable. Every existing
cases file is checked so first, without a model or a harness: one that fails is deleted and entered.
The plugin version each was checked at is kept in cases/checked_cases.json, and not checked again.
"""

import asyncio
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
from slimconfig import Config, Output, build_output, load_config, load_output, output_schema, write_output

import plugins
from plugins import Cases, pin, reference_tool, verify_task

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "cases"
BUGS = CASES / "plugin_bugs.json"
CHECKED = CASES / "checked_cases.json"
# The plugin's files the model reads, by suffix, and what it never reads.
SOURCE_SUFFIXES = {".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt", ".csv"}
NOT_SOURCE = {"uv.lock", ".env", "LICENSE"}
NEEDS_TOOLS = "needs the plugin's tools: the verifier rejects the reference's own answer in an empty workspace: "
# Why a pinned task is not checked: its reference's output, kept to the task's output fields, is no task output.
UNCHECKABLE = "unchecked: the reference's output is not a task output"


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
    timeout: float = MISSING
    sync_timeout: float = MISSING
    file_chars: int = MISSING
    source_chars: int = MISSING
    # The model's instructions, with {today} filled in, and its request, with the task filled in and
    # {pinning}: pinned_by, with the tool that pins the answer, or unpinned, for a task no tool pins.
    system_prompt: str = MISSING
    prompt: str = MISSING
    pinned_by: str = MISSING
    unpinned: str = MISSING


@dataclass
class PluginBugs(Output):
    """The plugins entered as having a bug, each with its task and why: never tried again."""

    plugins: list[dict[str, str]]


@dataclass
class CheckedCases(Output):
    """Each plugin whose cases file passed the empty-workspace check or is not checkable, with the plugin version it was checked at."""

    plugins: dict[str, str]


class Ledger:
    """The bugs and checked files, each written back as soon as an entry is added."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.bugs = load_output(str(BUGS), PluginBugs).plugins
        self.checked = load_output(str(CHECKED), CheckedCases).plugins

    def bug(self, plugin: str, task: str, reason: str) -> None:
        with self.lock:
            self.bugs.append({"plugin": plugin, "task": task, "reason": reason})
            write_output(str(BUGS), PluginBugs(plugins=self.bugs))
        print(f"{plugin} · {task}: entered as having a bug: {reason[:300]}", flush=True)

    def check(self, plugin: str, version: str) -> None:
        with self.lock:
            self.checked[plugin] = version
            write_output(str(CHECKED), CheckedCases(plugins=self.checked))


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
    for key in keys - {"context"}:
        if not isinstance(value[key], dict):
            raise ValueError(f'"{key}" must be a JSON object')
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
        tool = reference_tool(task)
        for arguments in cases.answer if tool is not None else []:
            if (needs := tools_needed(manifest, task, tool, arguments, config.timeout)) is not None:
                return needs
        return None


def make_case(config: MakeCasesConfig, client: OpenAI, spend: Spend, ledger: Ledger, plugin: str, version: str, task_id: str) -> dict[str, Any]:
    """Propose and check one task's case; write its cases file when one is kept."""
    record: dict[str, Any] = {"plugin": plugin, "task": task_id, "attempts": 0}
    path = CASES / f"{plugin}.json"
    try:
        with plugins.prepared_plugin(plugin, config.sync_timeout) as folder:
            manifest = plugins.load_manifest(folder)
            task = manifest.task(task_id)
            tool = reference_tool(task)
            if tool is None:
                keys, pinning = {"context", "input", "answer"}, config.unpinned
            else:
                keys, pinning = {"context", "input"}, config.pinned_by.format(tool=tool, description=manifest.tool(tool).description)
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
                        source=source_text(folder, config),
                    ),
                },
            ]
            error = None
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
                write_output(str(path), Cases(plugin=plugin, task=task.id, context=context, answer=[arguments], refuse=[]))
                record["file"] = str(path)
                ledger.check(plugin, version)
                print(f"{plugin} · {task_id}: made {path.name} on proposal {attempt}", flush=True)
                return record
            else:
                record["reason"] = f"no proposal of {config.attempts} was kept; the last: {error}"
    except (subprocess.SubprocessError, RuntimeError, ValueError, OSError) as failure:
        record["reason"] = f"the plugin or its task could not be readied: {type(failure).__name__}: {failure}"
    ledger.bug(plugin, task_id, record["reason"])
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
    existing = {path.stem: load_output(str(path), Cases) for path in sorted(CASES.glob("*.json")) if path.stem in versions}
    for plugin, cases in existing.items():
        if cases.plugin != plugin or cases.task != benchmarked.get(plugin):
            raise RuntimeError(f"cases/{plugin}.json holds {cases.plugin}'s {cases.task}, not {plugin}'s benchmarked task {benchmarked.get(plugin)}")
    ledger = Ledger()
    unchecked = sorted(plugin for plugin in existing if ledger.checked.get(plugin) != versions[plugin])
    print(f"{len(existing)} cases files; {len(unchecked)} to check for needing the plugin's tools", flush=True)
    if unchecked:
        plugins.isolate()

    def check(plugin: str) -> str | None:
        needs = check_existing(config, existing[plugin])
        if needs is None or needs == UNCHECKABLE:
            ledger.check(plugin, versions[plugin])
            print(f"{plugin}: {needs or 'checked'}", flush=True)
        else:
            (CASES / f"{plugin}.json").unlink()
            del existing[plugin]
            ledger.bug(plugin, benchmarked[plugin], needs)
        return needs

    with ThreadPoolExecutor(max_workers=config.workers) as pool:
        verdicts = dict(zip(unchecked, pool.map(check, unchecked)))
    buggy = {bug["plugin"] for bug in ledger.bugs}
    todo = [(p, t) for p, t in benchmarked.items() if p not in existing and p not in buggy and (config.only is None or p in config.only)]
    print(
        f"{len(rows)} plugins; {len(benchmarked)} with a task to benchmark, {len(rows) - len(benchmarked)} without;"
        f" {len(existing)} have cases files, {len(buggy)} are entered as having a bug; {len(todo)} to make",
        flush=True,
    )
    records = []
    if todo:
        if not os.environ.get("OPENROUTER_API_KEY"):
            raise RuntimeError("OPENROUTER_API_KEY is not set (put it in .env)")
        plugins.isolate()
        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], timeout=config.read_timeout, max_retries=2)
        spend = Spend(config)
        with ThreadPoolExecutor(max_workers=config.workers) as pool:
            records = list(pool.map(lambda item: make_case(config, client, spend, ledger, item[0], versions[item[0]], item[1]), todo))
        made = sum("file" in record for record in records)
        print(f"tried {len(records)} · made {made} · {spend.input_tokens:,} in / {spend.output_tokens:,} out · ${spend.cost:.4f}")
    needs_tools = [plugin for plugin, needs in verdicts.items() if needs not in (None, UNCHECKABLE)]
    print(f"checked {len(unchecked)} existing cases files · {len(needs_tools)} need the plugin's tools: {needs_tools}")
    return 0


if __name__ == "__main__":
    plugins.load_env()
    sys.exit(main(load_config(MakeCasesConfig, [str(ROOT / "make_cases.yaml"), *sys.argv[1:]])))
