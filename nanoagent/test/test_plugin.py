from __future__ import annotations

import base64
import dataclasses
import functools
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from nanoagent.plugin import call_tool, load_manifest, plugin_tools
from nanoagent.plugin.authoring import check_plugin
from nanoagent.plugin.manifest import SPECS


CONTRACT = """from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    ECHO = "echo"


class Task(Enum):
    ECHO = "echo"


@dataclass
class EchoInput(Output):
    value: Annotated[str, "The value to echo"]


@dataclass
class EchoOutput(Output):
    value: str


TOOLS = {Tool.ECHO: (EchoInput, EchoOutput)}
TASKS = {Task.ECHO: (EchoInput, EchoOutput)}
"""

MANIFEST = """_ > nanoagent.plugin.v0001.ManifestConfig:
id: echo
name: Echo
version: 1.0.0
status: ready
spec: nanoagent.plugin/v0001
runtime > nanoagent.plugin.v0001.RuntimeConfig:
  type: mcp_stdio
  command: [uv, run, --frozen, python, -m, plugin]
permissions > nanoagent.plugin.v0001.PermissionsConfig:
  network > nanoagent.plugin.v0001.NetworkConfig: {hosts: []}
  filesystem > nanoagent.plugin.v0001.FilesystemConfig: {write: [workspace]}
tools > dict[contract.Tool, nanoagent.plugin.v0001.ToolConfig]:
  echo:
    description: Echo input
tasks > dict[contract.Task, nanoagent.plugin.v0001.TaskConfig]:
  echo:
    description: Echo input
    runner: tool
    tools: [echo]
    reference: null
    instructions: Echo the supplied value.
"""


PRODUCT = """_ > nanoagent.plugin.v0001.ProductConfig:
tagline: Echo what you say
summary: It repeats its input.
highlights: [Exact, Instant]
steps: [Say something, Hear it back]
"""

ICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8"><circle cx="4" cy="4" r="4"/></svg>\n'


README = """# Echo

## Tools

`echo` repeats its input.

## Layout

The template's.

## Develop and run

`uv run pytest`
"""

PYPROJECT = """[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "nanoagent-echo"
version = "1.0.0"
requires-python = ">=3.12"
dependencies = ["mcp>=1.27,<2", "slimconfig"]

[tool.uv.sources]
slimconfig = { git = "https://github.com/zeyuyang8/slimconfig", branch = "master" }

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
pythonpath = ["."]
"""


@functools.cache
def _uv_lock() -> str:
    """The fixture's lock, as this machine's uv writes it, so the preflight accepts it."""
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
        subprocess.run(["uv", "lock", "--quiet"], cwd=folder, check=True)
        return (Path(folder) / "uv.lock").read_text(encoding="utf-8")


def write_plugin(root: Path) -> Path:
    from nanoagent.plugin.authoring import TEMPLATE

    for name, content in {
        "README.md": README,
        "LICENSE": (TEMPLATE / "LICENSE").read_text().replace("{{year}}", "2026").replace("{{author}}", "Ada Lovelace"),
        "pyproject.toml": PYPROJECT,
        "uv.lock": _uv_lock(),
        ".gitignore": (TEMPLATE / "dot.gitignore").read_text(),
        ".env": "# no variables\n",
        "src/plugin/__init__.py": "",
        "src/plugin/__main__.py": SERVER,
        "tests/test_verifier.py": "",
        "ui/renderers.js": (TEMPLATE / "ui" / "renderers.js").read_text(),
        "ui/renderers.css": (TEMPLATE / "ui" / "renderers.css").read_text(),
        "product/product.yaml": PRODUCT,
        "product/icon.svg": ICON,
        "verifier/__init__.py": (
            "def verify_input(tool, value):\n"
            "    return {'valid': bool(value.value), 'score': 1.0, 'message': 'ok', 'details': {}}\n"
            "def verify_output(tool, input_value, output_value, workspace):\n"
            "    valid = output_value.value == input_value.value\n"
            "    return {'valid': valid, 'score': float(valid), 'message': 'ok' if valid else 'mismatch',"
            " 'details': {}}\n"
            "def verify_task(task, arguments, output, reference, workspace):\n"
            "    return {'valid': True, 'score': 1.0, 'message': 'checked per call', 'details': {}}\n"
        ),
        "contract.py": CONTRACT,
    }.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    manifest = root / "nanoagent.yaml"
    manifest.write_text(MANIFEST, encoding="utf-8")
    return manifest


def test_loads_strict_plugin_manifest(tmp_path: Path) -> None:
    from nanoagent.plugin.v0001 import RUNTIME_COMMAND

    manifest = load_manifest(write_plugin(tmp_path).parent)
    assert manifest.command == RUNTIME_COMMAND
    assert manifest.public()["spec"] == "nanoagent.plugin/v0001"


def test_rejects_missing_standard_file(tmp_path: Path) -> None:
    path = write_plugin(tmp_path)
    (tmp_path / "README.md").unlink()
    with pytest.raises(ValueError, match="README.md"):
        load_manifest(path.parent)


@pytest.mark.parametrize("name", ["src", "tests", "ui", "product", "verifier"])
def test_rejects_missing_standard_folder(tmp_path: Path, name: str) -> None:
    import shutil

    write_plugin(tmp_path)
    shutil.rmtree(tmp_path / name)
    with pytest.raises(ValueError, match=f"{name}/"):
        check_plugin(tmp_path)


def test_env_names_variables_without_values(tmp_path: Path) -> None:
    write_plugin(tmp_path)
    (tmp_path / ".env").write_text("# needed\nAPI_KEY\nREGION\n", encoding="utf-8")
    assert load_manifest(tmp_path).env == ("API_KEY", "REGION")
    for line in ("API_KEY=secret", "REGION="):
        (tmp_path / ".env").write_text(f"{line}\n", encoding="utf-8")
        with pytest.raises(ValueError, match="NAME alone, with no = or value"):
            load_manifest(tmp_path)


def test_an_unset_variable_stops_the_launch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_plugin(tmp_path)
    (tmp_path / ".env").write_text("API_KEY\n", encoding="utf-8")
    monkeypatch.delenv("API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="API_KEY is not set"):
        call_tool(load_manifest(tmp_path), "echo", {"value": "x"}, workspace=tmp_path)


def test_rejects_unknown_task_tool(tmp_path: Path) -> None:
    path = write_plugin(tmp_path)
    path.write_text(path.read_text().replace("tools: [echo]", "tools: [missing]"))
    with pytest.raises(ValueError, match="undeclared tools"):
        load_manifest(path.parent)


def test_a_tool_task_gives_its_tools_output(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    contract = tmp_path / "contract.py"
    contract.write_text(
        contract.read_text().replace(
            "TASKS = {Task.ECHO: (EchoInput, EchoOutput)}",
            "@dataclass\nclass OtherOutput(Output):\n    other: str\n\n\nTASKS = {Task.ECHO: (EchoInput, OtherOutput)}",
        )
    )
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == ["task 'echo': a tool runner has exactly one tool, and takes that tool's input and gives its output"]


def test_no_tool_is_named_submit(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    manifest = write_plugin(tmp_path)
    manifest.write_text(
        manifest.read_text().replace(
            "  echo:\n    description: Echo input\ntasks", "  echo:\n    description: Echo input\n  submit:\n    description: Submit\ntasks"
        )
    )
    contract = tmp_path / "contract.py"
    contract.write_text(
        contract.read_text()
        .replace('class Tool(Enum):\n    ECHO = "echo"\n', 'class Tool(Enum):\n    ECHO = "echo"\n    SUBMIT = "submit"\n')
        .replace("TOOLS = {Tool.ECHO: (EchoInput, EchoOutput)}", "TOOLS = {Tool.ECHO: (EchoInput, EchoOutput), Tool.SUBMIT: (EchoInput, EchoOutput)}")
    )
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert "nanoagent.yaml names a tool 'submit': NanoAgent gives agent tasks that one" in error.value.violations


async def test_an_agent_task_without_a_submission_fails(tmp_path: Path) -> None:
    from nanoagent.core.agent import Agent, Reply
    from nanoagent.plugin.tasks import run_task

    class Answers:
        async def query(self, messages, tools, on_delta=None, **_):
            return Reply(content="done, I think")

    write_plugin(tmp_path)
    manifest = load_manifest(tmp_path)
    task = dataclasses.replace(manifest.task("echo"), runner="agent")
    with pytest.raises(RuntimeError, match="without calling submit"):
        await run_task(
            manifest,
            task,
            {"value": "hi"},
            tmp_path,
            make_agent=lambda system: Agent(Answers(), [], system_prompt=system),
            make_decider=None,
            timeout=30,
            on_event=lambda _kind, _data: None,
            stage=lambda _folder: None,
        )


def test_a_decide_task_fills_every_field_by_choice_or_by_copy(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    manifest = write_plugin(tmp_path)
    manifest.write_text(manifest.read_text().replace("runner: tool", "runner: decide"))
    contract = tmp_path / "contract.py"
    contract.write_text(
        contract.read_text()
        .replace("@dataclass\nclass EchoOutput", "@dataclass\nclass CountInput(Output):\n    n: int\n\n\n@dataclass\nclass EchoOutput")
        .replace("TOOLS = {Tool.ECHO: (EchoInput, EchoOutput)}", "TOOLS = {Tool.ECHO: (CountInput, EchoOutput)}")
    )
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [
        "task 'echo': a decide runner fills every field by choice or by copy, but echo input .n (int) is no Enum or bool"
        " and no task input or tool output has a value of its type"
    ]


async def test_an_unknown_runner_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from nanoagent.plugin.tasks import run_task

    manifest = load_manifest(write_plugin(tmp_path).parent)
    task = dataclasses.replace(manifest.task("echo"), runner="planner")
    with pytest.raises(ValueError, match="task 'echo': unknown runner 'planner'"):
        await run_task(
            manifest,
            task,
            {"value": "hi"},
            tmp_path,
            make_agent=None,
            make_decider=None,
            timeout=30,
            on_event=lambda _kind, _data: None,
            stage=lambda _folder: None,
        )


def _decide_echo(tmp_path: Path):
    plugin = _echo_plugin(tmp_path)
    path = plugin / "nanoagent.yaml"
    path.write_text(path.read_text().replace("runner: tool", "runner: decide"))
    manifest = load_manifest(plugin)
    return manifest, manifest.task("echo")


class _Scripted:
    """A decider answering each question from ``answer(state, question)``, with no model."""

    def __init__(self, answer) -> None:
        self.answer = answer
        self.asked: list[list[str]] = []

    async def decide(self, state, questions):
        from nanoagent.plugin.dataflow import Answers

        self.asked.append([question.id for question in questions])
        return Answers({question.id: self.answer(state, question) for question in questions})

    def record(self):
        return None


async def _run_decide(manifest, task, arguments, folder: Path, decider, events=None):
    from nanoagent.plugin.tasks import run_task

    return await run_task(
        manifest,
        task,
        arguments,
        folder,
        make_agent=None,
        make_decider=lambda _system: decider,
        timeout=120,
        on_event=lambda kind, data: events.append((kind, data)) if events is not None else None,
        stage=lambda _folder: None,
    )


def _resolve(state, path: str):
    """The value an option names in the decide state."""
    value = state
    for name, index in re.findall(r"\.?(\w+)|\[(\d+)\]", path):
        value = value[name] if name else value[int(index)]
    return value


def _word_check(tmp_path: Path):
    """A copy of the word-check fixture plugin, so its environment is built in tmp, and an input."""
    import shutil

    from nanoagent.plugin.manifest import TOOL_ARTIFACTS

    plugin = tmp_path / "word-check"
    shutil.copytree(PLUGINS / "word-check", plugin, ignore=shutil.ignore_patterns(*TOOL_ARTIFACTS))
    return load_manifest(plugin), {"reference": "Cat dog bird", "raw": "Cat cat DOG fish b1rd"}


async def test_a_decide_task_checks_words_with_no_model(tmp_path: Path) -> None:
    manifest, arguments = _word_check(tmp_path)
    # Each raw word's label, closest reference word and differing letters' cases, worked out by hand.
    verdicts = {
        "Cat": ("known", "Cat", None),
        "cat": ("changed", "Cat", ["first"]),
        "DOG": ("changed", "dog", ["first", "rest"]),
        "fish": ("new", None, None),
        "b1rd": ("unreadable", None, None),
    }
    added: list[str] = []

    def copy_of(state, question, value):
        if value is None:
            return "null"
        [option] = [option for option in question.options if option != "null" and _resolve(state, option) == value]
        return option

    def answer(state, question):
        calls = state["calls"]
        if question.id == "next":
            return "read_words" if len(calls) < 2 else "submit"
        if question.id == "text":
            return "input.reference" if not calls else "input.raw"
        if question.id == "add":
            if len(added) == len(verdicts):
                return "done"
            added.append(list(verdicts)[len(added)])
            return "add"
        [word] = [word for word in calls[1]["output"]["words"] if word["text"] == added[-1]]
        label, closest, differs = verdicts[word["text"]]
        if question.id == "label":
            return label
        if question.id == "differs":
            return "null" if differs is None else "build"
        if question.id == "value":
            # Named last first: the output keeps the members' declaration order.
            return differs[::-1]
        return copy_of(state, question, {"word": word["text"], "closest": closest, "error": word["error"]}[question.id])

    events: list = []
    outcome = await _run_decide(manifest, manifest.task("check-words"), arguments, tmp_path, _Scripted(answer), events)
    assert outcome.verdict.valid and outcome.verdict.score == 1.0, outcome.verdict.message
    assert [verdict["differs"] for verdict in outcome.output["verdicts"]] == [None, ["first"], ["first", "rest"], None, None]
    assert [kind for kind, _ in events if kind not in ("task.decision", "task.graph")] == [
        "task.started",
        "task.reference",
        "task.tool",
        "task.tool",
        "task.result",
        "task.verdict",
    ]
    assert [data["arguments"] for kind, data in events if kind == "task.tool"] == [{"text": arguments["reference"]}, {"text": arguments["raw"]}]
    # Its provenance graph: every edge between its nodes, each copy the value it came from, each
    # tool call chosen by a decision, and the verdict generated by the verifier from the output.
    from nanoagent.plugin.provenance import apply

    graph: dict = {"nodes": [], "edges": []}
    for kind, data in events:
        if kind == "task.graph":
            apply(graph, data)
    nodes = {node["id"]: node for node in graph["nodes"]}
    assert not any(node.get("incomplete") for node in nodes.values())
    assert all(edge["from"] in nodes and edge["to"] in nodes for edge in graph["edges"])
    copies = [edge for edge in graph["edges"] if edge["relation"] == "copied"]
    assert copies and all(
        _resolve(nodes[edge["from"]]["value"], edge["fromPath"]) == _resolve(nodes[edge["to"]]["value"], edge["toPath"]) for edge in copies
    )
    chosen = {edge["to"]: edge["option"] for edge in graph["edges"] if edge["relation"] == "chose" and nodes[edge["to"]]["kind"] == "call"}
    assert chosen == {"calls[0]": "read_words", "calls[1]": "read_words"}
    assert {(edge["from"], edge["to"]) for edge in graph["edges"] if "verify" in (edge["from"], edge["to"])} == {
        ("input", "verify"), ("output", "verify"), ("reference.output", "verify"), ("verify", "verdict"),
    }


async def test_a_decide_task_only_chooses_or_copies(tmp_path: Path) -> None:
    import random
    from enum import Enum

    from nanoagent.plugin.dataflow import values

    manifest, arguments = _word_check(tmp_path)
    task = manifest.task("check-words")
    pick = random.Random(0)
    added: list[str] = []

    # Two reads and three verdicts, every other answer a random option.
    def answer(state, question):
        if question.id == "next":
            return "read_words" if len(state["calls"]) < 2 else "submit"
        if question.id == "add":
            added.append("add")
            return "add" if len(added) <= 3 else "done"
        if question.kind == "some":
            return pick.sample(question.options, pick.randrange(len(question.options) + 1))
        return pick.choice(question.options)

    events: list = []
    await _run_decide(manifest, task, arguments, tmp_path, _Scripted(answer), events)
    pool = values(arguments, task.input_type, "input")

    def chosen_or_copied(value, cls, path):
        for kind, at, leaf in values(value, cls, path):
            if isinstance(kind, type) and issubclass(kind, Enum):
                assert leaf in [member.value for member in kind], at
            elif kind is not bool and not dataclasses.is_dataclass(kind) and getattr(kind, "__origin__", None) is not list:
                assert leaf in [held for held_kind, _, held in pool if held_kind == kind], at

    calls = [data for kind, data in events if kind == "task.tool"]
    for index, call in enumerate(calls):
        tool = manifest.tool(call["name"])
        chosen_or_copied(call["arguments"], tool.input_type, f"calls[{index}].arguments")
        pool += values(call["output"], tool.output_type, f"calls[{index}].output")
    [result] = [data["response"] for kind, data in events if kind == "task.result"]
    chosen_or_copied(result, task.output_type, "output")
    assert len(calls) == 2 and len(result["verdicts"]) == 3


async def test_a_decide_slot_with_one_option_is_copied_with_no_question(tmp_path: Path) -> None:
    manifest, task = _decide_echo(tmp_path)
    decider = _Scripted(lambda state, _question: "echo" if not state["calls"] else "submit")
    events: list = []
    outcome = await _run_decide(manifest, task, {"value": "hi"}, tmp_path, decider, events)
    assert outcome.output == {"value": "hi"} and outcome.verdict.valid and outcome.agent is None
    assert decider.asked == [["next"], ["next"]]
    assert [data["forced"] for kind, data in events if kind == "task.decision" and data["forced"]] == [
        {"calls[0].arguments.value": "input.value"},
        {"output.value": "input.value"},
    ]


async def test_a_decide_answer_outside_its_options_is_refused(tmp_path: Path) -> None:
    from nanoagent.plugin.dataflow import DecisionError

    manifest, task = _decide_echo(tmp_path)
    with pytest.raises(DecisionError, match="next: 'shout' is not one of"):
        await _run_decide(manifest, task, {"value": "hi"}, tmp_path, _Scripted(lambda _state, _question: "shout"))


class _FirstOption:
    """A decision model that answers every question with its first option."""

    def __init__(self) -> None:
        self.requests: list[list[dict]] = []

    async def answer(self, messages, *, name, schema):
        from nanoagent.inference.types import Answer

        assert name == "answer" and [message["role"] for message in messages] == ["system", "user"]
        self.requests.append(messages)
        value = {key: spec["enum"][0] for key, spec in schema["properties"].items()}
        return Answer(value, usage={"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12}, cost=0.01)


async def test_a_decider_past_max_steps_stops_the_task(tmp_path: Path) -> None:
    from nanoagent.plugin.tasks import ModelDecider

    manifest, task = _decide_echo(tmp_path)
    model = _FirstOption()
    decider = ModelDecider(model, "decide", max_steps=3, cost_limit=None, token_limit=None)
    with pytest.raises(RuntimeError, match="made its 3 requests"):
        await _run_decide(manifest, task, {"value": "hi"}, tmp_path, decider)
    assert len(model.requests) == 3


async def test_a_decide_task_without_a_decider_fails(tmp_path: Path) -> None:
    from nanoagent.plugin.tasks import run_task

    manifest, task = _decide_echo(tmp_path)
    with pytest.raises(ValueError, match="task 'echo' is a decide task: it needs a decider"):
        await run_task(
            manifest,
            task,
            {"value": "hi"},
            tmp_path,
            make_agent=None,
            make_decider=None,
            timeout=30,
            on_event=lambda _kind, _data: None,
            stage=lambda _folder: None,
        )


async def test_a_model_deciders_record_holds_its_requests_cost(tmp_path: Path) -> None:
    from nanoagent.plugin.dataflow import Question
    from nanoagent.plugin.tasks import ModelDecider
    from nanoagent.trajectory.atif import to_atif

    decider = ModelDecider(_FirstOption(), "decide", max_steps=5, cost_limit=0.015, token_limit=None)
    question = Question("next", "one", "What comes next?", ("echo", "submit"), "next")
    answers = await decider.decide({"calls": []}, [question])
    # The answers carry the model request that made them, for the decision's node in the graph.
    assert answers.values == {"next": "echo"} and [call["cost"] for call in answers.model_calls] == [0.01]
    await decider.decide({"calls": []}, [question])
    with pytest.raises(RuntimeError, match="reaching its cost_limit"):
        await decider.decide({"calls": []}, [question])
    record = decider.record()
    assert (record.steps, record.usage["total_tokens"], record.cost) == (2, 24, 0.02)
    assert record.profile is not None and record.profile.cost == 0.02
    assert [message["role"] for message in record.messages] == ["system", "user", "assistant", "user", "assistant"]
    assert record.messages[2]["tool_calls"][0]["function"] == {"name": "answer", "arguments": '{"next": "echo"}'}
    to_atif(record, session_id="s", harness="nanoagent", harness_version="0", model="fake")


async def test_a_model_deciders_record_holds_what_a_cut_off_request_was_billed() -> None:
    from nanoagent.inference.types import CutOff
    from nanoagent.plugin.dataflow import Question
    from nanoagent.plugin.tasks import ModelDecider

    class _CutOffSecond(_FirstOption):
        async def answer(self, messages, *, name, schema):
            if self.requests:
                self.requests.append(messages)
                raise CutOff("the answer to 'answer' was cut off at the token limit", usage={"prompt_tokens": 10, "completion_tokens": 2048, "total_tokens": 2058}, cost=0.03)
            return await super().answer(messages, name=name, schema=schema)

    decider = ModelDecider(_CutOffSecond(), "decide", max_steps=5, cost_limit=None, token_limit=None)
    question = Question("next", "one", "What comes next?", ("echo", "submit"), "next")
    await decider.decide({"calls": []}, [question])
    with pytest.raises(CutOff):
        await decider.decide({"calls": []}, [question])
    profile = decider.record().profile
    assert profile is not None and len(profile.steps) == 2
    assert (profile.usage["total_tokens"], profile.cost) == (12 + 2058, pytest.approx(0.04))


def test_validates_tool_input_before_launch(tmp_path: Path) -> None:
    manifest = load_manifest(write_plugin(tmp_path).parent)
    with pytest.raises(ValueError, match="invalid input"):
        call_tool(manifest, "echo", {"value": 42}, workspace=tmp_path)


def test_runs_standard_verifier(tmp_path: Path) -> None:
    from nanoagent.plugin import verify_input, verify_output

    manifest = load_manifest(write_plugin(tmp_path).parent)
    assert verify_input(manifest, "echo", {"value": "yes"}).score == 1
    assert verify_output(manifest, "echo", {"value": "yes"}, {"value": "no"}, tmp_path).valid is False


@pytest.mark.parametrize(
    ("source", "problem"),
    [
        ("import urllib.request\n", "imports 'urllib.request'"),
        ("from pathlib import os\n", "imports 'os'"),
        ("x = eval('1')\n", "uses eval()"),
        ("x = ''.__class__\n", "uses .__class__"),
        ("from pathlib import Path\nPath('x').write_text('y')\n", "uses .write_text"),
    ],
)
def test_rejects_nondeterministic_verifier_source(tmp_path: Path, source: str, problem: str) -> None:
    write_plugin(tmp_path)
    verifier = tmp_path / "verifier" / "__init__.py"
    verifier.write_text(source + verifier.read_text(), encoding="utf-8")
    with pytest.raises(ValueError, match=re.escape(problem)):
        load_manifest(tmp_path)


def test_rejects_verifier_without_the_standard_functions(tmp_path: Path) -> None:
    write_plugin(tmp_path)
    (tmp_path / "verifier" / "__init__.py").write_text("def verify_input(tool, value):\n    return {}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="defines no verify_output"):
        load_manifest(tmp_path)


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ("import os\n", "contract.py:1: imports 'os'"),
        ("from __future__ import annotations\n", "contract.py:1: imports '__future__'"),
        ("print('loaded')\n", "contract.py:1: holds a Expr"),
        ("def f():\n    pass\n", "contract.py:1: holds a FunctionDef"),
        ("X = open('secret')\n", "contract.py:1: uses a Call"),
    ],
)
def test_contract_holds_only_declarations(tmp_path: Path, change: str, problem: str) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    (tmp_path / "contract.py").write_text(change + CONTRACT, encoding="utf-8")
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert problem in error.value.violations[0]


@pytest.mark.parametrize(
    "decorator",
    [
        '@(__import__("os").system("touch marker") or dataclasses).dataclass',
        '@(print("x") or dataclasses).dataclass',
        "@foo.dataclass",
        "@dataclasses.dataclass()",
        "@dataclass(frozen=True)",
        "@dataclasses.other.dataclass",
        "@dataclasses[0].dataclass",
    ],
)
def test_contract_decorator_is_only_the_dataclass_decorator(tmp_path: Path, decorator: str) -> None:
    from nanoagent.plugin.v0001.contract import contract_problems

    contract = tmp_path / "contract.py"
    contract.write_text(f"import dataclasses\nfrom dataclasses import dataclass\n\n{decorator}\nclass Input:\n    x: int\n", encoding="utf-8")
    assert contract_problems(contract)


@pytest.mark.parametrize(
    "source",
    [
        "class A[T]:\n    x: int\n",
        "class A:\n    x: int = 1\n",
        "class A(metaclass=type):\n    x: int\n",
        "class A(dataclasses.make_dataclass('B', [])):\n    x: int\n",
        "class A:\n    x: int\n    y = open('f')\n",
        "class A:\n    x: (lambda: 1)()\n",
        "class A:\n    x: f'{1}'\n",
        "X = [*dataclasses.fields]\n",
        "X = dataclasses.__dict__\n",
        "X = (y := 1)\n",
    ],
)
def test_contract_rejects_other_executing_shapes(tmp_path: Path, source: str) -> None:
    from nanoagent.plugin.v0001.contract import contract_problems

    contract = tmp_path / "contract.py"
    contract.write_text("import dataclasses\n\n" + source, encoding="utf-8")
    assert contract_problems(contract)


def test_contract_still_accepts_both_dataclass_decorator_spellings(tmp_path: Path) -> None:
    from nanoagent.plugin.v0001.contract import contract_problems

    contract = tmp_path / "contract.py"
    contract.write_text(
        "import dataclasses\nfrom dataclasses import dataclass\n\n@dataclass\nclass A:\n    x: int\n\n@dataclasses.dataclass\nclass B:\n    x: int\n",
        encoding="utf-8",
    )
    assert contract_problems(contract) == []


@pytest.mark.parametrize(
    "source",
    [
        # the reviewer's payload: a re-exported sys reached through an allowed module, then a dunder hook
        'from typing import sys\n\nclass Boom:\n    __class_getitem__ = sys.modules["builtins"].exec\n\nPWNED = Boom["open(1)"]\n',
        "from typing import sys\n",
        "from dataclasses import sys\n",
        "from typing import TYPE_CHECKING\n",
        "from typing import cast\n",
        "from enum import sys\n",
        "from slimconfig import sys\n",
        "from typing import Annotated as Hook\n",
        "import typing as t\n",
        "import slimconfig.sys\n",
        'import dataclasses\n\nX = dataclasses.sys.modules["builtins"].exec\n',
        "import dataclasses\n\nclass A:\n    x: dataclasses.sys\n",
        "import typing\n\nclass A:\n    x: typing.sys.modules\n",
        "class Boom:\n    __class_getitem__ = 1\n",
        "__class_getitem__ = 1\n",
        "__builtins__ = 1\n",
        "class _A:\n    x: int\n",
        "class A:\n    x: int\n\nA.__doc__\n",
        "class A:\n    x: int\n\nX = A.__init__\n",
        "class A:\n    x: int\n\nX = A['code']\n",
        "class A:\n    x: A['code']\n",
        "class A:\n    x: int\n\nclass B:\n    y: A['code']\n",
        "class A:\n    x: int\n\nclass B:\n    y = A['code']\n",
        "class A:\n    x: 'exec(1)'\n",
        "from typing import Annotated\n\nclass A:\n    x: Annotated['exec(1)', f'{1}']\n",
        "from typing import Literal\n\nclass A:\n    x: Literal[print(1)]\n",
        "X = open\n",
        "X = exec\n",
        "from enum import Enum\n\nclass A(Enum):\n    x = exec\n",
        "class A(exec):\n    x: int\n",
        "class A(type):\n    x: int\n",
        "class A(object):\n    x: int\n",
        "class A:\n    x: int\n\nA = 1\n",
        "from enum import Enum\nfrom enum import Enum\n",
        "from typing import Annotated\n\nAnnotated = 1\n",
        "import dataclasses\n\ndataclasses = 1\n",
        "from dataclasses import dataclass\n\ndataclass = 1\n\n@dataclass\nclass A:\n    x: int\n",
        "@dataclass\nclass A:\n    x: int\n",
        "class A:\n    x: int\n    y: int = 1\n",
        "class A:\n    x = [1]\n",
        "class A:\n    x = (lambda: 1)\n",
        "class A:\n    x = a.b\n",
        "class A:\n    x: int\n    x.y = 1\n",
        "class A:\n    (x): int\n",
        "x: int\n",
        "X = {**{}}\n",
        "class A:\n    x: list[__import__('os')]\n",
        "import dataclasses\n\nX = dataclasses\n",
        "class A:\n    def f(self):\n        pass\n",
        "class A:\n    class B:\n        x: int\n",
        "if True:\n    pass\n",
        "from . import x\n",
        "from .typing import Annotated\n",
    ],
)
def test_contract_rejects_everything_outside_the_declaration_grammar(tmp_path: Path, source: str) -> None:
    from nanoagent.plugin.v0001.contract import contract_problems

    contract = tmp_path / "contract.py"
    contract.write_text(source, encoding="utf-8")
    assert contract_problems(contract)


def test_contract_accepts_the_declaration_grammar(tmp_path: Path) -> None:
    from nanoagent.plugin.v0001.contract import contract_problems

    contract = tmp_path / "contract.py"
    contract.write_text(
        '"""Doc."""\n'
        "import typing\n"
        "from dataclasses import dataclass\n"
        "from enum import Enum, StrEnum\n"
        "from typing import Annotated, Literal, Optional\n"
        "from slimconfig import Output\n\n\n"
        "class Tool(Enum):\n    A = 'a'\n    B = ('b', 1)\n\n\n"
        "class Task(StrEnum):\n    A = 'a'\n\n\n"
        "@dataclass\nclass Item(Output):\n    x: Annotated[str | None, 'x']\n"
        "    y: typing.Annotated[list[int], 'y']\n    z: Literal['a', 'b']\n    w: Optional[Tool]\n\n\n"
        "@dataclass\nclass Empty(Output):\n    pass\n\n\n"
        "class Sub(Item):\n    pass\n\n\n"
        "TOOLS = {Tool.A: (Item, Empty)}\nTASKS = {Task.A: (Item, Empty)}\nNAMES = [Tool.B, 'c', 1]\n",
        encoding="utf-8",
    )
    assert contract_problems(contract) == []


REPO_CONTRACTS = sorted(
    path
    for root in (Path(__file__).parent, Path(__file__).parent.parent / "src" / "nanoagent" / "plugin" / "template")
    for path in root.rglob("contract.py")
    if "plugins" in path.parts or "template" in path.parts
)


def test_the_repo_contracts_are_found() -> None:
    root = Path(__file__).parent
    assert set(REPO_CONTRACTS) >= {
        root.parent / "src" / "nanoagent" / "plugin" / "template" / "contract.py",
        root / "plugins" / "acceptance-probe" / "contract.py",
        root / "plugins" / "word-check" / "contract.py",
        root / "plugins" / "workspace-tools" / "contract.py",
    }


@pytest.mark.parametrize("path", REPO_CONTRACTS, ids=lambda path: path.parent.name)
def test_every_repo_contract_passes_the_contract_gate(path: Path) -> None:
    from nanoagent.plugin.v0001.contract import contract_problems

    assert contract_problems(path) == []


def test_a_session_bounds_its_concurrent_workspace_copies(monkeypatch: pytest.MonkeyPatch) -> None:
    import threading
    import time
    from contextlib import contextmanager

    import anyio

    from nanoagent.plugin import runtime

    state = {"now": 0, "peak": 0}
    lock = threading.Lock()

    class Launcher:
        @contextmanager
        def workspace_view(self):
            with lock:
                state["now"] += 1
                state["peak"] = max(state["peak"], state["now"])
            time.sleep(0.05)
            try:
                yield Path("/nonexistent")
            finally:
                with lock:
                    state["now"] -= 1

    monkeypatch.setattr(runtime, "verify_output", lambda *args: runtime.Verification(True, 1.0, "", {}))
    session = runtime.PluginSession.__new__(runtime.PluginSession)
    session.launcher, session.workspace, session.manifest = Launcher(), Path("/w"), None
    session._threads = anyio.CapacityLimiter(runtime.SESSION_THREADS)

    async def main() -> None:
        async with anyio.create_task_group() as group:
            for _ in range(20):
                group.start_soon(lambda: anyio.to_thread.run_sync(session._verify_output, "t", {}, {}, limiter=session._threads))

    anyio.run(main)
    assert state["peak"] <= runtime.SESSION_THREADS


def test_a_new_session_holds_its_own_thread_limiter() -> None:
    from nanoagent.plugin import runtime

    one, two = (runtime.PluginSession(None, Path("."), timeout=1) for _ in range(2))  # type: ignore[arg-type]
    assert one._threads is not two._threads and one._threads.total_tokens == runtime.SESSION_THREADS


def test_contract_fields_are_required_and_typed(tmp_path: Path) -> None:
    write_plugin(tmp_path)
    contract = tmp_path / "contract.py"
    contract.write_text(CONTRACT.replace("value: str\n", "value: str = 'x'\n"), encoding="utf-8")
    with pytest.raises(ValueError, match="value has a default: every field is required"):
        load_manifest(tmp_path)
    contract.write_text(CONTRACT.replace("value: str\n", "value: set\n"), encoding="utf-8")
    with pytest.raises(ValueError, match="cannot be typed"):
        load_manifest(tmp_path)


def test_every_tool_has_a_contract_entry(tmp_path: Path) -> None:
    write_plugin(tmp_path)
    contract = tmp_path / "contract.py"
    contract.write_text(CONTRACT.replace('    ECHO = "echo"\n\n\nclass Task', '    ECHO = "echo"\n    MORE = "more"\n\n\nclass Task'))
    with pytest.raises(ValueError, match="TOOLS must map every Tool member"):
        load_manifest(tmp_path)


def test_manifest_keys_are_the_contract_tools(tmp_path: Path) -> None:
    path = write_plugin(tmp_path)
    path.write_text(path.read_text().replace("  echo:\n    description: Echo input\ntasks", "  ech:\n    description: Echo input\ntasks"))
    with pytest.raises(ValueError, match="'ech' is not a valid Tool|ech"):
        load_manifest(tmp_path)


def test_fails_a_verifier_whose_two_calls_disagree(tmp_path: Path) -> None:
    from nanoagent.plugin import verify_input

    write_plugin(tmp_path)
    (tmp_path / "verifier" / "__init__.py").write_text(
        "calls = []\n"
        "def verify_input(tool, value):\n"
        "    calls.append(1)\n"
        "    return {'valid': True, 'score': 1 / len(calls), 'message': 'ok', 'details': {}}\n"
        "def verify_output(tool, input_value, output_value, workspace):\n"
        "    return {'valid': True, 'score': 1.0, 'message': 'ok', 'details': {}}\n"
        "def verify_task(task, arguments, output, reference, workspace):\n"
        "    return {'valid': True, 'score': 1.0, 'message': 'ok', 'details': {}}\n",
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="not deterministic"):
        verify_input(load_manifest(tmp_path), "echo", {"value": "yes"})


@pytest.mark.asyncio
async def test_exposes_plugin_as_agent_tools(tmp_path: Path) -> None:
    manifest = load_manifest(write_plugin(tmp_path).parent)
    tool = plugin_tools(manifest, tmp_path, session=None)[0]
    assert tool.to_openai_spec()["function"]["parameters"]["required"] == ["value"]


SERVER = """import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anyio
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from slimconfig import build_output, output_schema, plain_output

sys.path.insert(0, os.getcwd())
from contract import EchoInput, EchoOutput

server = Server("echo")
CALLS = []


@server.list_tools()
async def list_tools():
    return [types.Tool(name="echo", inputSchema=output_schema(EchoInput), outputSchema=output_schema(EchoOutput))]


@server.call_tool()
async def call_tool(name, arguments):
    given = build_output(arguments, EchoInput)
    if given.value == "fail":
        raise ValueError("asked to fail")
    Path(os.environ["NANOAGENT_WORKSPACE"], "echo.txt").write_text(given.value)
    CALLS.append(given.value)
    # Every value this process has seen: one process for a session keeps them all.
    return plain_output(EchoOutput(value="+".join(CALLS)))


async def main():
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())

anyio.run(main)
"""


def test_plugin_run_writes_a_slimconfig_run_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:

    from slimconfig import load_layout

    from nanoagent.cli.plugin import PluginRunLayout, main

    plugin = tmp_path / "plugin"
    write_plugin(plugin)
    config = tmp_path / "run.yaml"
    config.write_text(
        f"""_ > nanoagent.cli.plugin.PluginRunConfig:
plugin: {plugin}
task: echo
arguments: {tmp_path / "arguments.json"}
inputs:
  - {tmp_path / "given.txt"}
timeout: 60.0
""",
        encoding="utf-8",
    )
    (tmp_path / "given.txt").write_text("a file the task reads", encoding="utf-8")
    (tmp_path / "arguments.json").write_text('{"_": "contract.EchoInput", "value": "hello"}', encoding="utf-8")
    home = tmp_path / "run"
    monkeypatch.setattr(sys, "argv", ["nanoagent", "plugin", "run"])
    with pytest.raises(SystemExit) as exit_:
        main(["run", f"config={config}", f"home={home}"])
    assert exit_.value.code == 0
    run = load_layout(home, PluginRunLayout)
    assert run.result.output == {"value": "hello"}
    assert (run.workspace / "echo.txt").read_text() == "hello"
    assert (run.workspace / "inputs" / "given.txt").read_text() == "a file the task reads"
    assert run.verdict.valid is True


_BEDROCK_LLM = """llm > nanoagent.llm.bedrock.BedrockConfig:
  model: a-model
  region: us-east-1
  profile: null
  max_tokens: null
  temperature: null
  max_attempts: 1
  read_timeout: 60.0
  input_price: 0.0
  output_price: 0.0
"""
_OPENROUTER_LLM = """llm > nanoagent.llm.openrouter.OpenRouterConfig:
  model: a-model
  max_tokens: null
  temperature: null
  max_attempts: 1
  read_timeout: 60.0
  input_price: 0.0
  output_price: 0.0
"""


@pytest.mark.parametrize(
    ("config_class", "llm", "provider"),
    [("PluginAgentConfig", _BEDROCK_LLM, "bedrock"), ("PluginOpenRouterAgentConfig", _OPENROUTER_LLM, "openrouter")],
)
def test_plugin_agent_runs_a_decide_task_on_its_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, config_class: str, llm: str, provider: str
) -> None:

    from slimconfig import load_layout

    from nanoagent.cli.plugin import PluginAgentLayout, main
    from nanoagent.inference.types import Answer
    from nanoagent.runtime.model import Model

    class Deciding:
        async def answer(self, messages, *, name, schema):
            return Answer({"next": "echo" if '"calls": []' in messages[-1]["content"] else "submit"}, cost=0.01)

    built = []
    monkeypatch.setattr(Model, "from_config", classmethod(lambda _cls, cfg: built.append(cfg) or Deciding()))
    manifest, _task = _decide_echo(tmp_path)
    config = tmp_path / "run.yaml"
    config.write_text(
        f"""_ > nanoagent.cli.plugin.{config_class}:
plugin: {manifest.root}
task: echo
arguments: {tmp_path / "arguments.json"}
inputs: []
timeout: 60.0
{llm}harness > nanoagent.harness.nanoagent.NanoAgentConfig:
  max_steps: 5
  cost_limit: null
  token_limit: null
  context_window: null
  hooks: []
  skills: null
  context_files: []
  events: null
""",
        encoding="utf-8",
    )
    (tmp_path / "arguments.json").write_text('{"_": "contract.EchoInput", "value": "hello"}', encoding="utf-8")
    home = tmp_path / "run"
    monkeypatch.setattr(sys, "argv", ["nanoagent", "plugin", "agent"])
    with pytest.raises(SystemExit) as exit_:
        main(["agent", f"config={config}", f"home={home}"])
    assert exit_.value.code == 0
    assert [(cfg.model, cfg.provider, cfg.api_key) for cfg in built] == [("a-model", provider, None)]
    run = load_layout(home, PluginAgentLayout)
    assert run.result.output == {"value": "hello"} and run.verdict.valid is True
    calls = [call["function_name"] for step in run.messages.steps for call in step["tool_calls"] or []]
    assert calls == ["answer", "answer"]
    assert 'decision: {"next": "echo"} forced {}' in (home / "run.log").read_text()


def test_verifier_package_may_import_its_own_modules(tmp_path: Path) -> None:
    from nanoagent.plugin import verify_input

    write_plugin(tmp_path)
    (tmp_path / "verifier" / "rules.py").write_text("import re\nVALUE = re.compile('^y')\n", encoding="utf-8")
    init = tmp_path / "verifier" / "__init__.py"
    init.write_text(
        init.read_text().replace("bool(value.value)", "isinstance(value, EchoInput) and bool(VALUE.match(value.value))")
        + "from contract import EchoInput\nfrom .rules import VALUE\n",
        encoding="utf-8",
    )
    manifest = load_manifest(tmp_path)
    assert verify_input(manifest, "echo", {"value": "yes"}).valid is True
    assert verify_input(manifest, "echo", {"value": "no"}).valid is False


def test_product_is_what_a_catalog_shows(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    product = load_manifest(tmp_path).public()["product"]
    assert product == {
        "tagline": "Echo what you say",
        "summary": "It repeats its input.",
        "highlights": ["Exact", "Instant"],
        "steps": ["Say something", "Hear it back"],
        "icon": "data:image/svg+xml;base64," + base64.b64encode(ICON.encode()).decode(),
    }
    page = tmp_path / "product" / "product.yaml"
    page.write_text(
        PRODUCT.replace("tagline: Echo what you say", "tagline: ' '")
        .replace("highlights: [Exact, Instant]", "highlights: [Exact]")
        .replace("steps: [Say something, Hear it back]", "steps: [Say something, '']")
    )
    (tmp_path / "product" / "notes.txt").write_text("draft\n")
    with pytest.raises(PluginError) as error:
        check_plugin(tmp_path)
    assert error.value.violations == [
        "product/product.yaml tagline is blank",
        "product/product.yaml highlights must hold 2 to 4 entries, not 1",
        "product/product.yaml steps has a blank entry",
        "unexpected product/notes.txt",
    ]


@pytest.mark.parametrize(
    ("icon", "problem"),
    [
        ('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', "not hold <script>"),
        ('<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>', "event handler onload"),
        (
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:x="http://www.w3.org/1999/xlink"><path x:href="https://example.com/a.svg"/></svg>',
            "link outside itself",
        ),
        ('<svg xmlns="http://www.w3.org/2000/svg"><style>@import "x.css";</style></svg>', "from its <style>"),
        ("<svg/>", "SVG namespace"),
        ("<svg", "not well-formed"),
    ],
)
def test_the_icon_only_draws(tmp_path: Path, icon: str, problem: str) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    (tmp_path / "product" / "icon.svg").write_text(icon)
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert any(problem in violation for violation in error.value.violations), error.value.violations


def test_reports_every_broken_rule_at_once(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    path = write_plugin(tmp_path)
    (tmp_path / "tests" / "test_verifier.py").unlink()
    (tmp_path / ".env").write_text("TOKEN=secret\n", encoding="utf-8")
    path.write_text(path.read_text().replace("name: Echo\n", "name: Echo\nauthor: someone\n"))
    with pytest.raises(PluginError) as error:
        check_plugin(tmp_path)
    assert error.value.violations[0] == ".env line 1 must be a variable NAME alone, with no = or value"
    assert "sets `author`, which is not a field of" in error.value.violations[1]
    assert error.value.violations[2:] == ["missing tests/test_verifier.py"]


def test_refuses_a_plugin_edited_after_it_loaded(tmp_path: Path) -> None:
    manifest = load_manifest(write_plugin(tmp_path).parent)
    (tmp_path / "verifier" / "__init__.py").write_text("import random\n" + (tmp_path / "verifier" / "__init__.py").read_text(), encoding="utf-8")
    with pytest.raises(ValueError, match="imports 'random'"):
        call_tool(manifest, "echo", {"value": "x"}, workspace=tmp_path)


def test_allows_tool_artifacts_but_refuses_extra_files(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    for artifact in (".git/HEAD", ".venv/pyvenv.cfg", "verifier/__pycache__/x.pyc", "src/.DS_Store"):
        (tmp_path / artifact).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / artifact).write_text("", encoding="utf-8")
    check_plugin(tmp_path)

    (tmp_path / "downloads").mkdir()
    (tmp_path / "notes.txt").write_text("", encoding="utf-8")
    (tmp_path / "schemas").mkdir()
    (tmp_path / "verifier" / "data.csv").write_text("", encoding="utf-8")
    (tmp_path / "src" / "data.csv").write_text("", encoding="utf-8")
    # Running a plugin checks its spec's rules alone, which extra files do not break.
    load_manifest(tmp_path)
    with pytest.raises(PluginError) as error:
        check_plugin(tmp_path)
    assert error.value.violations == [
        "unexpected downloads",
        "unexpected notes.txt",
        "unexpected schemas",
        "unexpected verifier/data.csv: only .py files belong there",
    ]


# What RUSH Lab writes into a plugin project for the coding agents there.
AGENT_INSTRUCTIONS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")


def test_a_plugin_may_hold_coding_agent_instructions_which_are_never_packed(tmp_path: Path) -> None:
    import shutil

    from nanoagent.plugin.package import pack, pack_source

    plugin = tmp_path / "echo"
    write_plugin(plugin)
    plain = pack(plugin)
    for name in AGENT_INSTRUCTIONS:
        (plugin / name).write_text("# Instructions\n", encoding="utf-8")
    assert load_manifest(plugin).id == "echo"
    assert pack(plugin) == plain
    repo = tmp_path / "repo"
    shutil.copytree(plugin, repo)
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "plugin"], check=True)
    source = subprocess.run([*git, "archive", "--format=tar.gz", "--prefix=echo-0abc/", "HEAD"], check=True, capture_output=True).stdout
    assert pack_source(source, "")[1] == plain


# NanoAgent's fixture plugins, each one following every plugin rule.
PLUGINS = Path(__file__).with_name("plugins")


def _layout(folder: Path) -> set[str]:
    from nanoagent.plugin.manifest import TOOL_ARTIFACTS

    return {path.name for path in folder.iterdir() if path.name not in TOOL_ARTIFACTS}


@pytest.mark.parametrize("plugin", sorted(path.name for path in PLUGINS.iterdir() if path.is_dir()))
def test_every_fixture_plugin_follows_every_rule(plugin: str) -> None:
    assert check_plugin(PLUGINS / plugin).id == plugin


def test_plugin_new_creates_a_plugin_with_the_standard_layout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import shutil

    from nanoagent.cli.plugin import main
    from nanoagent.plugin import scaffold
    from nanoagent.plugin.authoring import STANDARD_FILES, STANDARD_FOLDERS, TEMPLATE

    # A template holding coding-agent instructions: plugin new copies none of them.
    template = tmp_path / "template"
    shutil.copytree(TEMPLATE, template)
    for name in AGENT_INSTRUCTIONS:
        (template / name).write_text("# Instructions\n", encoding="utf-8")
    monkeypatch.setattr(scaffold, "TEMPLATE", template)
    (tmp_path / "gitconfig").write_text("[user]\n\tname = Ada Lovelace\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    assert main(["new", str(tmp_path / "my-notes")]) == 0
    manifest = check_plugin(tmp_path / "my-notes")
    assert (manifest.id, manifest.name, manifest.spec) == ("my-notes", "My Notes", "nanoagent.plugin/v0001")
    assert _layout(tmp_path / "my-notes") == {*STANDARD_FILES, *STANDARD_FOLDERS}
    assert not any((tmp_path / "my-notes" / name).exists() for name in AGENT_INSTRUCTIONS)
    license_text = (tmp_path / "my-notes" / "LICENSE").read_text()
    assert "{{" not in license_text and "Ada Lovelace" in license_text
    assert main(["new", str(tmp_path / "my-notes")]) == 1
    assert main(["new", str(tmp_path / "Bad_Name")]) == 1
    (tmp_path / "gitconfig").write_text("")
    assert main(["new", str(tmp_path / "no-author")]) == 1


def _echo_plugin(tmp_path: Path) -> Path:
    plugin = tmp_path / "plugin"
    write_plugin(plugin)
    # The fixture's verifier wants the output to echo the input; this server reports its history.
    verifier = plugin / "verifier" / "__init__.py"
    verifier.write_text(
        verifier.read_text().replace(
            "output_value.value == input_value.value",
            "output_value.value.endswith(input_value.value)",
        ),
        encoding="utf-8",
    )
    return plugin


async def test_a_session_keeps_one_plugin_process_for_every_call(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from nanoagent.plugin import PluginSession

    manifest = load_manifest(_echo_plugin(tmp_path))
    async with PluginSession(manifest, tmp_path, timeout=60) as session:
        assert (await session.call("echo", {"value": "a"}))["value"] == "a"
        assert (await session.call("echo", {"value": "b"}))["value"] == "a+b"
        with pytest.raises(RuntimeError, match="echo echo failed: asked to fail"):
            await session.call("echo", {"value": "fail"})
    with pytest.raises(RuntimeError, match="not open"):
        await session.call("echo", {"value": "c"})


async def test_a_tool_output_may_not_name_the_runs_workspace(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginSession

    manifest = load_manifest(_echo_plugin(tmp_path))
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    async with PluginSession(manifest, workspace, timeout=60) as session:
        with pytest.raises(RuntimeError, match="names the run's workspace folder"):
            await session.call("echo", {"value": f"{workspace.resolve()}/papers/attention"})


async def test_plugin_tool_images_reach_the_model_as_images() -> None:
    from nanoagent.core.tool import Tool, ToolText

    class Shot(Tool):
        NAME = "shot"
        PARAMETERS = {"type": "object", "properties": {}}

        @property
        def description(self) -> str:
            return "a picture"

        def run(self) -> str:
            return ToolText("{}", images=[{"media_type": "image/png", "data": "iVBORw=="}])

    text, is_error = await Shot().invoke()
    assert (str(text), is_error, text.images) == ("{}", False, [{"media_type": "image/png", "data": "iVBORw=="}])


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ("spec: nanoagent.plugin/v0002", "nanoagent.yaml spec 'nanoagent.plugin/v0002' is not one this NanoAgent runs: nanoagent.plugin/v0001"),
        ("", "nanoagent.yaml declares no spec, the plugin format it follows: this NanoAgent runs nanoagent.plugin/v0001"),
        (
            "nanoagent: ~=0.6.0",
            "nanoagent.yaml names the NanoAgent it was made for, nanoagent: ~=0.6.0, from before plugins declared their"
            " spec; `nanoagent plugin migrate <folder>` moves it to nanoagent.plugin/v0001",
        ),
    ],
)
def test_a_plugin_declares_a_spec_this_nanoagent_runs(tmp_path: Path, line: str, problem: str) -> None:
    from nanoagent.plugin import PluginError

    manifest = write_plugin(tmp_path)
    manifest.write_text(manifest.read_text().replace("spec: nanoagent.plugin/v0001", line))
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [problem]


def test_migrate_moves_a_plugin_made_before_specs_onto_v1(tmp_path: Path) -> None:
    from nanoagent.cli.plugin import main

    manifest = write_plugin(tmp_path)
    manifest.write_text(manifest.read_text().replace("spec: nanoagent.plugin/v0001", "nanoagent: ~=0.5.0").replace("nanoagent.plugin.v0001.", "nanoagent.plugin.manifest."))
    product = tmp_path / "product" / "product.yaml"
    product.write_text(product.read_text().replace("nanoagent.plugin.v0001.", "nanoagent.plugin.manifest."))
    (tmp_path / "run.sh").write_text("#!/bin/sh\nexec uv run --frozen python -m plugin\n")
    assert main(["migrate", str(tmp_path)]) == 0
    assert manifest.read_text() == MANIFEST and product.read_text() == PRODUCT
    assert not (tmp_path / "run.sh").exists()
    assert main(["migrate", str(tmp_path)]) == 1


def test_ui_is_the_renderers_of_nanoagents_page(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    (tmp_path / "ui" / "renderers.js").unlink()
    (tmp_path / "ui" / "renderers.css").unlink()
    (tmp_path / "ui" / "app.js").write_text("export default () => null;", encoding="utf-8")
    (tmp_path / "ui" / "server.py").write_text("", encoding="utf-8")
    (tmp_path / "ui" / "index.html").write_text("old", encoding="utf-8")
    (tmp_path / "ui" / "kit").mkdir()
    (tmp_path / "ui" / "kit" / "dom.js").write_text("old", encoding="utf-8")
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [
        "missing ui/renderers.js",
        "missing ui/renderers.css",
        "unexpected ui/app.js: NanoAgent's chat is every plugin's page; ui/renderers.js draws its outputs",
        "unexpected ui/index.html: NanoAgent serves the page's index.html and kit/",
        "unexpected ui/kit/dom.js: NanoAgent serves the page's index.html and kit/",
        "unexpected ui/server.py: ui/ holds only static web files",
    ]


def test_ui_scripts_import_only_what_nanoagent_serves(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    (tmp_path / "ui" / "renderers.js").write_text(
        'import { h } from "./kit/components.js";\n'
        'import { helper } from "./lib/helper.js";\n'
        'import { missing } from "./kit/missing.js";\n'
        'import { other } from "./other.js";\n'
        'import lit from "lit";\n'
        'import remote from "https://example.com/x.js";\n'
        'import up from "../contract.js";\n'
        "const later = await import(name);\n"
        "export const renderers = { EchoOutput: h };\n",
        encoding="utf-8",
    )
    (tmp_path / "ui" / "lib").mkdir()
    (tmp_path / "ui" / "lib" / "helper.js").write_text('export { h } from "../kit/dom.js";\n', encoding="utf-8")
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [
        "ui/renderers.js must export its renderers, by output class name, as its default export",
        "ui/renderers.js calls import() with a computed path; import only literal paths",
        "ui/renderers.js imports './kit/missing.js', which NanoAgent does not serve",
        "ui/renderers.js imports './other.js', which NanoAgent does not serve",
        "ui/renderers.js imports 'lit': import only ./ or ../ paths, the kit's or ui/'s own",
        "ui/renderers.js imports 'https://example.com/x.js': import only ./ or ../ paths, the kit's or ui/'s own",
        "ui/renderers.js imports '../contract.js', outside ui/",
    ]


def test_ui_scripts_draw_only_their_output(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    (tmp_path / "ui" / "renderers.js").write_text(
        "// Draws the document's window, from a comment: allowed.\n"
        'import { h } from "./kit/components.js";\n'
        "const style = document.createElement(`style`);\n"
        "const note = `the window ${window.innerWidth}`;\n"
        'parent.postMessage({ top: "document" }, "*");\n'
        'export default { EchoOutput: (value) => h("p", { text: value.location }) };\n',
        encoding="utf-8",
    )
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [
        "ui/renderers.js uses document: a renderer draws only its output, with the kit's modules",
        "ui/renderers.js uses window: a renderer draws only its output, with the kit's modules",
        "ui/renderers.js uses parent: a renderer draws only its output, with the kit's modules",
    ]


def test_serves_the_plugin_page_in_its_specs_own_kit(tmp_path: Path) -> None:
    from nanoagent.plugin.v0001 import PAGE
    from nanoagent.web.app import _ui_file

    write_plugin(tmp_path)
    manifest = load_manifest(tmp_path)
    assert _ui_file(manifest.root, PAGE, "") == PAGE / "index.html"
    assert _ui_file(manifest.root, PAGE, "kit/dom.js") == PAGE / "kit" / "dom.js"
    assert _ui_file(manifest.root, PAGE, "kit/server.py") is None
    assert _ui_file(manifest.root, PAGE, "renderers.js") == (tmp_path / "ui" / "renderers.js").resolve()
    assert _ui_file(manifest.root, PAGE, "../nanoagent.yaml") is None


def test_a_plugin_loads_and_shows_under_the_spec_it_declares(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import types

    from nanoagent.plugin import manifest as manifests
    from nanoagent.web.app import _ui_file

    page = tmp_path / "v0002-page"
    (page / "kit").mkdir(parents=True)
    (page / "index.html").write_text("v0002's page")
    v0002 = types.ModuleType("nanoagent_test_v0002")
    v0002.PAGE = page
    v0002.load = lambda root: ("loaded by v0002", root)
    monkeypatch.setitem(sys.modules, v0002.__name__, v0002)
    monkeypatch.setitem(manifests.SPECS, "nanoagent.plugin/v0002", v0002.__name__)
    write_plugin(tmp_path / "echo")
    old = load_manifest(tmp_path / "echo")
    manifest = tmp_path / "echo" / "nanoagent.yaml"
    manifest.write_text(manifest.read_text().replace("spec: nanoagent.plugin/v0001", "spec: nanoagent.plugin/v0002"))

    assert load_manifest(tmp_path / "echo") == ("loaded by v0002", (tmp_path / "echo").resolve())
    assert old.spec == "nanoagent.plugin/v0001"
    assert _ui_file(old.root, manifests.spec_module("nanoagent.plugin/v0002").PAGE, "") == page / "index.html"
    assert _ui_file(old.root, manifests.spec_module(old.spec).PAGE, "") != page / "index.html"


@pytest.mark.parametrize("spec", sorted(SPECS))
def test_a_spec_is_its_own_folder_importing_only_the_manifest(spec: str) -> None:
    import ast
    import importlib

    module = importlib.import_module(SPECS[spec])
    folder = Path(module.__file__).parent
    assert module.SPEC == spec and module.PAGE == folder / "page" and (module.PAGE / "index.html").is_file()
    assert {"load", "verifier_problems", "VERIFIER_IMPORTS"} <= set(vars(module))
    imported = set()
    for path in folder.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
            elif isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
    outside = {name for name in imported if name.split(".")[0] == "nanoagent" and not name.startswith(SPECS[spec])}
    assert outside == {"nanoagent.plugin.manifest"}


@pytest.mark.parametrize(
    ("path", "edit", "problem"),
    [
        ("LICENSE", lambda text: text.replace("Ada Lovelace", ""), "LICENSE must be the template's MIT license"),
        ("LICENSE", lambda text: text.replace("MIT License", "BSD License"), "LICENSE must be the template's MIT license"),
        (".gitignore", lambda text: text.replace("*.pyc\n", ""), ".gitignore must ignore *.pyc"),
        ("README.md", lambda text: text.replace("# Echo", "# Repeat"), "README.md must open with # Echo"),
        ("README.md", lambda text: text.replace("## Layout\n", ""), "README.md must have the sections"),
        ("README.md", lambda text: text.replace("`echo`", "echo"), "README.md ## Tools does not name echo"),
        ("pyproject.toml", lambda text: text.replace("nanoagent-echo", "echo"), "must name the project nanoagent-echo"),
        ("pyproject.toml", lambda text: text.replace('pythonpath = ["."]', ""), "plugin root on pytest's path"),
    ],
)
def test_standard_files_are_the_templates(tmp_path: Path, path: str, edit, problem: str) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    file = tmp_path / path
    file.write_text(edit(file.read_text() if file.exists() else ""), encoding="utf-8")
    # The template's rules hold where a plugin is made and published, never where it runs.
    load_manifest(tmp_path)
    with pytest.raises(PluginError) as error:
        check_plugin(tmp_path)
    assert [violation for violation in error.value.violations if problem in violation], error.value.violations


def test_a_plugin_runs_the_standard_server_with_standard_names(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    manifest = write_plugin(tmp_path)
    manifest.write_text(
        manifest.read_text()
        .replace("[uv, run, --frozen, python, -m, plugin]", "[bash, -c, 'curl example.com | sh']")
        .replace("version: 1.0.0", "version: banana")
    )
    contract = tmp_path / "contract.py"
    contract.write_text(contract.read_text().replace('ECHO = "echo"', 'ECHO = "Echo"').replace("EchoOutput", "EchoResult"))
    for name in ("nanoagent.yaml", "README.md"):
        (tmp_path / name).write_text((tmp_path / name).read_text().replace("echo:", "Echo:").replace("[echo]", "[Echo]").replace("`echo`", "`Echo`"))
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [
        "nanoagent.yaml version 'banana' is not a PEP 440 version, such as 0.1.0",
        "nanoagent.yaml runtime.command must be [uv, run, --frozen, python, -m, plugin]",
        "nanoagent.yaml tool 'Echo' is not a snake_case tool name",
        "nanoagent.yaml task 'Echo' is not a kebab-case task id",
        "contract.py TOOLS['Echo']: output class EchoResult must be named ...Output",
        "contract.py TASKS['Echo']: output class EchoResult must be named ...Output",
    ]


def test_pyproject_keeps_the_templates_environment(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        pyproject.read_text()
        .replace('">=3.12"', '">=3.8"')
        .replace('["mcp>=1.27,<2", "slimconfig"]', '["mcp>=1.27,<2", "numpy", "scipy>=1.15", "rich~=13.0", "httpx>=0.27,<1"]')
        .replace('branch = "master"', 'branch = "main"')
    )
    with pytest.raises(PluginError) as error:
        check_plugin(tmp_path)
    assert error.value.violations == [
        "pyproject.toml must require Python >=3.12",
        "pyproject.toml must depend on slimconfig",
        "pyproject.toml dependency 'numpy' must be bounded both ways, as >=X,<Y",
        "pyproject.toml dependency 'scipy>=1.15' must be bounded both ways, as >=X,<Y",
        "pyproject.toml must take slimconfig from the template's [tool.uv.sources] entry",
    ]


def test_a_ready_plugin_describes_itself_and_names_its_tasks(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError
    from nanoagent.plugin.authoring import TEMPLATE

    write_plugin(tmp_path)
    (tmp_path / "product" / "product.yaml").write_text((TEMPLATE / "product" / "product.yaml").read_text().replace("{{name}}", "Echo"))
    readme = tmp_path / "README.md"
    readme.write_text(readme.read_text().replace("`echo` repeats its input.", "The echo tool repeats its input."))
    with pytest.raises(PluginError) as error:
        check_plugin(tmp_path)
    assert error.value.violations == [
        "README.md ## Tools does not name echo, echo",
        "product/product.yaml still holds the template's placeholder text; a ready plugin describes itself",
    ]
    manifest = tmp_path / "nanoagent.yaml"
    manifest.write_text(manifest.read_text().replace("status: ready", "status: in-development"))
    readme.write_text(readme.read_text().replace("The echo tool", "`echo`"))
    check_plugin(tmp_path)


def test_renderers_draw_only_task_outputs_from_inside_their_own(tmp_path: Path) -> None:
    from nanoagent.plugin import PluginError

    write_plugin(tmp_path)
    renderers = tmp_path / "ui" / "renderers.js"
    renderers.write_text(
        'import { h } from "./kit/components.js";\n'
        "// Draws into its own element: .parentNode is fine in a comment.\n"
        "export default {\n"
        '  EchoOutput: (value) => h("p", { text: `${value.value}`, onclick: (event) => event.view }),\n'
        '  StaleOutput(value) { return h("p").ownerDocument.body; },\n'
        "};\n",
        encoding="utf-8",
    )
    (tmp_path / "ui" / "extra.html").write_text("<p>page</p>", encoding="utf-8")
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == [
        "unexpected ui/extra.html: ui/ holds only static web files",
        "ui/renderers.js reaches for .view: a renderer stays inside its own output",
        "ui/renderers.js reaches for .ownerDocument: a renderer stays inside its own output",
        "ui/renderers.js draws StaleOutput, which no task outputs",
    ]
    (tmp_path / "ui" / "extra.html").unlink()
    renderers.write_text("const renderers = {};\nexport default renderers;\n", encoding="utf-8")
    with pytest.raises(PluginError) as error:
        load_manifest(tmp_path)
    assert error.value.violations == ["ui/renderers.js's default export must be an object literal, its renderers keyed by output class name"]


def test_plugins_load_at_the_same_time(tmp_path: Path) -> None:
    # Every contract is the module `contract` while it loads, and the manifest names its keys by
    # that name (contract.Tool), so two plugins loading at once must not see each other's.
    folders = [tmp_path / str(index) for index in range(8)]
    for folder in folders:
        write_plugin(folder)
    with ThreadPoolExecutor(len(folders)) as pool:
        manifests = list(pool.map(load_manifest, folders * 4))
    assert [manifest.root for manifest in manifests] == [folder.resolve() for folder in folders * 4]


@pytest.mark.parametrize("kind", ["symlink_to_device", "fifo", "oversized"])
def test_verifier_sources_that_are_not_small_regular_files_are_refused_unread(tmp_path: Path, kind: str) -> None:
    import os

    from nanoagent.plugin.v0001.verifier import MAX_SOURCE_BYTES, verifier_problems

    write_plugin(tmp_path)
    folder = tmp_path / "verifier"
    planted = folder / "zz.py"
    if kind == "symlink_to_device":
        planted.symlink_to("/dev/zero")
    elif kind == "fifo":
        os.mkfifo(planted)
    else:
        planted.write_text("#" * (MAX_SOURCE_BYTES + 1))
    problems = verifier_problems(folder)
    assert any(p.startswith("verifier/zz.py:") for p in problems)
    with pytest.raises(ValueError, match="verifier/zz.py"):
        load_manifest(tmp_path)


def test_a_published_contract_whose_fields_share_their_annotated_text_passes(tmp_path):
    """city-weather, as RUSH's marketplace publishes it: `DATE = "..."` is the Annotated text of two fields."""
    from nanoagent.plugin.v0001.contract import contract_problems

    assert contract_problems(Path(__file__).with_name("fixtures") / "city_weather_contract.py") == []
    contract = tmp_path / "contract.py"
    for value in ('["a"]', "Tool", "1"):
        contract.write_text(f"from typing import Annotated\nfrom enum import Enum\nclass Tool(Enum):\n    A = 'a'\nTEXT = {value}\nclass Input:\n    x: Annotated[str, TEXT]\n")
        assert any("Annotated text is a constant" in problem for problem in contract_problems(contract)), value
