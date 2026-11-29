from __future__ import annotations

import copy
import dataclasses
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from nanoagent.core.agent import Agent, Reply, StopReason, ToolCall
from nanoagent.core.tool import Tool
from nanoagent.execution.events import EventWriter
from nanoagent.plugin import load_manifest
from nanoagent.plugin.provenance import apply
from nanoagent.plugin.tasks import PREFETCH, first_call, run_task
from nanoagent.trajectory.native import IncrementalTrajectoryWriter, to_dict
from test_plugin import write_plugin

PLUGINS = Path(__file__).with_name("plugins")


class Record(Tool):
    """Look up a team's record."""

    NAME = "record"
    PARAMETERS = {"type": "object", "properties": {"team": {"type": "string"}}, "required": ["team"]}

    def run(self, team: str) -> str:
        if team == "nobody":
            raise ValueError("no such team")
        return json.dumps({"team": team, "wins": 3})


class Scripted:
    """A model that gives ``replies`` in turn, keeping the messages of each request."""

    def __init__(self, *replies: Reply) -> None:
        self.replies = list(replies)
        self.requests: list[list[dict[str, Any]]] = []

    async def query(self, messages, tools, on_delta=None, **_):
        self.requests.append(copy.deepcopy(messages))
        return self.replies.pop(0)


def _call(team: str = "Foxes") -> ToolCall:
    return ToolCall(id=PREFETCH, name="record", arguments=json.dumps({"team": team}))


def _asked(call: ToolCall) -> dict[str, Any]:
    """``call`` as the assistant message the harness gives for it, which says the call was the harness's."""
    return {
        "role": "assistant",
        "content": None,
        "reasoning_content": "The harness made this call before the first request, from the values the run was started with.",
        "tool_calls": [{"id": call.id, "type": "function", "function": {"name": call.name, "arguments": call.arguments}}],
    }


def _steps(profile) -> list[tuple[int, int, list[str]]]:
    """Each step of ``profile``: its number, how many requests it made and the calls it ran."""
    return [(step.step, len(step.model_calls), [call.id for call in step.tool_calls]) for step in profile.steps]


async def test_the_first_request_already_reads_a_prefetched_calls_result() -> None:
    model = Scripted(Reply(content="Three."))
    result = await Agent(model, [Record()], system_prompt="s").run("How many wins do the Foxes have?", prefetch=[_call()])
    assert model.requests == [
        [
            {"role": "system", "content": "s"},
            {"role": "user", "content": "How many wins do the Foxes have?"},
            _asked(_call()),
            {"role": "tool", "tool_call_id": PREFETCH, "content": '{"team": "Foxes", "wins": 3}'},
        ]
    ]
    assert (result.answer, result.steps, result.stop_reason) == ("Three.", 1, StopReason.ANSWER)
    assert result.tool_calls == [{"id": PREFETCH, "name": "record", "arguments": {"team": "Foxes"}, "output": '{"team": "Foxes", "wins": 3}', "is_error": False}]
    # The calls are step 0, which makes no request; the first request is step 1, as in any run.
    assert _steps(result.profile) == [(0, 0, [PREFETCH]), (1, 1, [])]
    assert [step["model"] for step in result.step_durations] == [0.0, result.step_durations[1]["model"]]


async def test_a_prefetch_spends_none_of_max_steps() -> None:
    reply = Reply(content=None, tool_calls=[ToolCall(id="call-1", name="record", arguments='{"team": "Lynx"}')])
    model = Scripted(reply, Reply(content="Both have three."))
    result = await Agent(model, [Record()], system_prompt="s", max_steps=2).run("Compare them.", prefetch=[_call()])
    assert (result.steps, result.stop_reason, len(model.requests)) == (2, StopReason.ANSWER, 2)
    assert [call["id"] for call in result.tool_calls] == [PREFETCH, "call-1"]
    assert _steps(result.profile) == [(0, 0, [PREFETCH]), (1, 1, ["call-1"]), (2, 1, [])]


async def test_every_prefetched_call_is_made_and_answered_in_the_one_turn() -> None:
    model = Scripted(Reply(content="Three each."))
    calls = [_call("Foxes"), ToolCall(id="prefetch1", name="record", arguments='{"team": "Lynx"}')]
    result = await Agent(model, [Record()], system_prompt="s").run("Compare them.", prefetch=calls)
    asked, *answers = model.requests[0][2:]
    assert [call["id"] for call in asked["tool_calls"]] == [PREFETCH, "prefetch1"]
    assert [(answer["tool_call_id"], answer["content"]) for answer in answers] == [(PREFETCH, '{"team": "Foxes", "wins": 3}'), ("prefetch1", '{"team": "Lynx", "wins": 3}')]
    assert _steps(result.profile) == [(0, 0, [PREFETCH, "prefetch1"]), (1, 1, [])]


async def test_a_prefetched_call_that_fails_reaches_the_model_as_the_tools_error() -> None:
    model = Scripted(Reply(content="There is no such team."))
    result = await Agent(model, [Record()], system_prompt="s").run("And nobody?", prefetch=[_call("nobody")])
    assert model.requests[0][-1] == {"role": "tool", "tool_call_id": PREFETCH, "content": "Error: ValueError: no such team"}
    assert [call["is_error"] for call in result.tool_calls] == [True]
    assert result.stop_reason is StopReason.ANSWER


async def test_a_prefetch_is_reported_as_step_0_before_any_request(tmp_path: Path) -> None:
    model = Scripted(Reply(content="Three."))
    seen: list[tuple[Any, ...]] = []
    events = EventWriter(tmp_path / "events.ndjson")
    await Agent(model, [Record()], system_prompt="s", events=events).run(
        "How many?",
        prefetch=[_call()],
        on_tool=lambda event: seen.append((event["type"], event["id"], len(model.requests))),
        on_step=lambda partial: seen.append((partial.stop_reason, partial.steps, _steps(partial.profile), len(model.requests))),
    )
    events.close()
    assert seen == [
        ("tool_start", PREFETCH, 0),
        (StopReason.RUNNING, 0, [(0, 0, [PREFETCH])], 0),
        (StopReason.ANSWER, 1, [(0, 0, [PREFETCH]), (1, 1, [])], 1),
    ]
    tool, step, done = [json.loads(line) for line in (tmp_path / "events.ndjson").read_text().splitlines()]
    assert (tool["type"], tool["id"], tool["name"], tool["arguments"]) == ("tool", PREFETCH, "record", {"team": "Foxes"})
    assert (step["type"], step["step"], step["metrics"]["step"], step["metrics"]["model_calls"]) == ("step", 0, 0, [])
    assert (done["type"], done["steps"], [step["step"] for step in done["metrics"]["steps"]]) == ("done", 1, [0, 1])


async def test_a_saved_trajectory_times_a_prefetch_as_a_turn_of_its_own(tmp_path: Path) -> None:
    reply = Reply(content=None, tool_calls=[ToolCall(id="call-1", name="record", arguments='{"team": "Lynx"}')])
    model = Scripted(reply, Reply(content="Both have three."))
    writer = IncrementalTrajectoryWriter(tmp_path / "run.traj.json")
    result = await Agent(model, [Record()], system_prompt="s").run("Compare them.", prefetch=[_call()], on_step=writer.save)
    turns = [message for message in to_dict(result)["messages"] if message["role"] == "assistant"]
    # One step each: the prefetch, the reply that called a tool, and the answer.
    assert [turn["durations"] for turn in turns] == result.step_durations and len(turns) == 3
    assert turns[0]["durations"]["model"] == 0.0 and turns[0]["tool_calls"][0]["id"] == PREFETCH
    assert writer.path.read_text() == json.dumps(to_dict(result), indent=2)


async def test_a_limit_that_leaves_no_request_still_records_the_prefetch() -> None:
    model = Scripted()
    result = await Agent(model, [Record()], system_prompt="s", cost_limit=0.0).run("How many?", prefetch=[_call()])
    assert (result.stop_reason, result.steps, model.requests) == (StopReason.COST_LIMIT, 0, [])
    assert _steps(result.profile) == [(0, 0, [PREFETCH])]


class Counting:
    """Hooks that keep each trigger with the step it was given."""

    def __init__(self) -> None:
        self.fired: list[tuple[str, int]] = []

    def __getattr__(self, trigger: str):
        if trigger not in ("session_start", "before_llm", "before_tool", "after_tool"):
            raise AttributeError(trigger)
        return lambda ctx: self.fired.append((trigger, ctx.step))


async def test_hooks_see_a_prefetched_call_before_the_first_request() -> None:
    from nanoagent.core.hooks import Hooks

    module = Counting()
    await Agent(Scripted(Reply(content="Three.")), [Record()], system_prompt="s", hooks=Hooks([module])).run("How many?", prefetch=[_call()])
    assert module.fired == [("session_start", 0), ("before_tool", 0), ("after_tool", 0), ("before_llm", 0)]


def test_a_tasks_input_fixes_the_call_of_its_one_tool_when_it_declares_the_tools_input() -> None:
    manifest = load_manifest(PLUGINS / "acceptance-probe")
    probe, arguments = manifest.task("probe"), {"token": "abc", "wait_seconds": 0.5}
    declared = manifest.tool("wait").input["properties"]["wait_seconds"]

    def with_wait_seconds(schema: dict[str, Any]):
        """The probe task with its wait_seconds field declared as ``schema``."""
        given = copy.deepcopy(probe.input)
        given["properties"]["wait_seconds"] = schema
        return dataclasses.replace(probe, input=given)

    # The task holds the tool's one field, declared as the tool declares it, beside a field of its
    # own: the call takes the tool's field and nothing else.
    assert first_call(manifest, with_wait_seconds(declared), arguments) == ToolCall(id=PREFETCH, name="wait", arguments='{"wait_seconds": 0.5}')
    # No call is fixed when the task has another tool to start with, or none,
    assert first_call(manifest, dataclasses.replace(with_wait_seconds(declared), tools=("wait", "digest")), arguments) is None
    assert first_call(manifest, dataclasses.replace(with_wait_seconds(declared), tools=()), arguments) is None
    # when the task declares the field in other words (as the plugin does), as another type or
    # within other bounds,
    assert probe.input["properties"]["wait_seconds"] != declared
    assert first_call(manifest, probe, arguments) is None
    assert first_call(manifest, with_wait_seconds({**declared, "type": "string"}), arguments) is None
    assert first_call(manifest, with_wait_seconds({**declared, "minimum": 0}), arguments) is None
    # or when it does not have the field at all.
    assert first_call(manifest, manifest.task("ab-report"), arguments) is None


def _echo_agent(tmp_path: Path):
    """The echo plugin with its echo task worked by an agent, and a workspace for it."""
    manifest = load_manifest(write_plugin(tmp_path / "plugin").parent)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    return manifest, dataclasses.replace(manifest.task("echo"), runner="agent"), workspace


async def _work(manifest, task, workspace: Path, model: Scripted, *, prefetch: bool, value: str = "hi"):
    """Run ``task`` on ``model``: its outcome, its provenance graph, and its events in order,
    each with its kind."""
    graph: dict[str, Any] = {"nodes": [], "edges": []}
    events: list[tuple[str, dict[str, Any]]] = []

    def on_event(kind: str, data: dict[str, Any]) -> None:
        if kind == "task.graph":
            apply(graph, data)
        events.append((kind, data))

    outcome = await run_task(
        manifest,
        task,
        {"value": value},
        workspace,
        make_agent=lambda system: Agent(model, [], system_prompt=system),
        make_decider=None,
        timeout=60,
        on_event=on_event,
        stage=lambda _folder: None,
        prefetch=prefetch,
    )
    return outcome, graph, events


def _submits(value: str = "hi") -> list[Reply]:
    return [Reply(content=None, tool_calls=[ToolCall(id="call-1", name="submit", arguments=json.dumps({"value": value}))]), Reply(content="Echoed.")]


async def test_an_agent_task_starts_from_its_first_calls_result(tmp_path: Path) -> None:
    manifest, task, workspace = _echo_agent(tmp_path)
    model = Scripted(*_submits())
    outcome, graph, events = await _work(manifest, task, workspace, model, prefetch=True)
    # The plugin ran the call in the task's workspace, and the agent's first request read its output.
    assert (workspace / "echo.txt").read_text() == "hi"
    call = ToolCall(id=PREFETCH, name="echo", arguments='{"value": "hi"}')
    assert [message["role"] for message in model.requests[0]] == ["system", "user", "assistant", "tool"]
    assert model.requests[0][2:] == [_asked(call), {"role": "tool", "tool_call_id": PREFETCH, "content": '{"value": "hi"}'}]
    assert len(model.requests) == 2
    assert outcome.output == {"value": "hi"} and outcome.verdict.valid is True
    assert [call["name"] for call in outcome.agent.tool_calls] == ["echo", "submit"]
    assert [kind for kind, _ in events if kind != "task.graph"] == ["task.started", "task.tool", "task.tool", "task.answer", "task.result", "task.verdict"]
    # Its graph draws the call as copied from the task's input, with no request having made it,
    # and its output as what the first request used.
    edges = {(edge["from"], edge["relation"], edge["to"]) for edge in graph["edges"]}
    assert {
        ("input", "copied", "calls[0].arguments"),
        ("calls[0].arguments", "used", "calls[0]"),
        ("calls[0]", "generated", "calls[0].output"),
        ("calls[0].output", "used", "steps[0]"),
        ("steps[0]", "generated", "calls[1].arguments"),
        ("calls[1].arguments", "used", "verify"),
    } <= edges
    assert not [edge for edge in edges if edge[1:] == ("generated", "calls[0].arguments")]
    [copied] = [edge for edge in graph["edges"] if edge["relation"] == "copied"]
    assert (copied["fromPath"], copied["toPath"]) == ("value", "value")
    nodes = {node["id"]: node for node in graph["nodes"]}
    assert nodes["calls[0].arguments"]["value"] == {"value": "hi"} and nodes["calls[0]"]["duration_s"] > 0
    assert not any(node.get("running") or node.get("incomplete") for node in nodes.values())


async def test_the_graph_shows_a_prefetched_call_from_the_moment_it_starts(tmp_path: Path) -> None:
    manifest, task, workspace = _echo_agent(tmp_path)
    _outcome, _graph, events = await _work(manifest, task, workspace, Scripted(*_submits()), prefetch=True)
    # Before the call ends (its task.tool event), its node is there with its arguments, running.
    before = [patch for _, patch in events[: [kind for kind, _ in events].index("task.tool")]]
    made = {patch["node"]["id"]: patch["node"] for patch in before if patch.get("op") == "node"}
    assert (made["calls[0]"]["label"], made["calls[0]"]["running"]) == ("echo", True)
    assert made["calls[0].arguments"]["value"] == {"value": "hi"}
    assert {"op": "edge", "edge": {"from": "input", "to": "calls[0].arguments", "relation": "copied", "fromPath": "value", "toPath": "value"}} in before


async def test_a_prefetched_call_the_plugin_fails_is_drawn_and_reported_as_failed(tmp_path: Path) -> None:
    manifest, task, workspace = _echo_agent(tmp_path)
    model = Scripted(*_submits("fail"))
    _outcome, graph, events = await _work(manifest, task, workspace, model, prefetch=True, value="fail")
    failure = "Error: RuntimeError: echo echo failed: asked to fail"
    assert model.requests[0][-1] == {"role": "tool", "tool_call_id": PREFETCH, "content": failure}
    assert [(data["name"], data["isError"]) for kind, data in events if kind == "task.tool"] == [("echo", True), ("submit", False)]
    nodes = {node["id"]: node for node in graph["nodes"]}
    assert (nodes["calls[0]"]["isError"], nodes["calls[0]"]["running"], nodes["calls[0].output"]["value"]) == (True, False, failure)


async def test_a_model_call_with_the_harness_made_calls_id_is_drawn_as_the_models(tmp_path: Path) -> None:
    manifest, task, workspace = _echo_agent(tmp_path)
    again = Reply(content=None, tool_calls=[ToolCall(id=PREFETCH, name="echo", arguments='{"value": "hi"}')])
    outcome, graph, _events = await _work(manifest, task, workspace, Scripted(again, *_submits()), prefetch=True)
    # Three calls, each a node of its own: the harness's, the model's with the same id, and submit.
    assert outcome.verdict.valid is True
    assert sorted(node["id"] for node in graph["nodes"] if node["kind"] == "call" and node["id"].startswith("calls")) == ["calls[0]", "calls[1]", "calls[2]"]
    edges = {(edge["from"], edge["relation"], edge["to"]) for edge in graph["edges"]}
    assert {("input", "copied", "calls[0].arguments"), ("steps[0]", "generated", "calls[1].arguments"), ("steps[1]", "generated", "calls[2].arguments")} <= edges
    assert ("input", "copied", "calls[1].arguments") not in edges


async def test_a_task_runs_as_before_without_prefetch(tmp_path: Path) -> None:
    manifest, task, workspace = _echo_agent(tmp_path)
    model = Scripted(*_submits())
    outcome, graph, _events = await _work(manifest, task, workspace, model, prefetch=False)
    assert [message["role"] for message in model.requests[0]] == ["system", "user"]
    assert [call["name"] for call in outcome.agent.tool_calls] == ["submit"]
    assert not [edge for edge in graph["edges"] if edge["relation"] == "copied"]


async def test_a_prefetch_is_refused_for_a_task_whose_input_fixes_no_call(tmp_path: Path) -> None:
    manifest, task, workspace = _echo_agent(tmp_path)
    for refused, problem in (
        (dataclasses.replace(task, tools=()), "its input fixes no first call"),
        (manifest.task("echo"), "is a tool task"),
    ):
        with pytest.raises(ValueError, match=problem):
            await _work(manifest, refused, workspace, Scripted(*_submits()), prefetch=True)


def _plugin_agent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, model: Scripted, run: str, harness: str):
    """`nanoagent plugin agent` on the echo task as an agent task, on ``model``, its config holding
    the lines ``run`` and its harness block the lines ``harness``: the run folder it wrote."""
    from slimconfig import load_layout

    from nanoagent.cli.plugin import PluginAgentLayout, main
    from nanoagent.runtime.model import Model

    monkeypatch.setattr(Model, "from_config", classmethod(lambda _cls, _cfg: model))
    manifest = write_plugin(tmp_path / "plugin")
    manifest.write_text(manifest.read_text().replace("runner: tool", "runner: agent"))
    config = tmp_path / "run.yaml"
    config.write_text(
        f"""_ > nanoagent.cli.plugin.PluginOpenRouterAgentConfig:
plugin: {manifest.parent}
task: echo
arguments: {tmp_path / "arguments.json"}
inputs: []
timeout: 60.0
{run}llm > nanoagent.llm.openrouter.OpenRouterConfig:
  model: a-model
  max_tokens: null
  temperature: null
  max_attempts: 1
  read_timeout: 60.0
  input_price: 0.0
  output_price: 0.0
harness > nanoagent.harness.nanoagent.NanoAgentConfig:
  max_steps: 5
  cost_limit: null
  token_limit: null
  context_window: null
  hooks: []
  skills: null
  context_files: []
  events: null
{harness}""",
        encoding="utf-8",
    )
    (tmp_path / "arguments.json").write_text('{"_": "contract.EchoInput", "value": "hi"}', encoding="utf-8")
    home = tmp_path / "run"
    monkeypatch.setattr(sys, "argv", ["nanoagent", "plugin", "agent"])
    with pytest.raises(SystemExit) as exit_:
        main(["agent", f"config={config}", f"home={home}"])
    assert exit_.value.code == 0
    return load_layout(home, PluginAgentLayout)


def test_plugin_agent_takes_prefetch_and_tables_from_its_config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    model = Scripted(*_submits())
    run = _plugin_agent(tmp_path, monkeypatch, model, "prefetch: true\n", "  tables: true\n")
    # prefetch: the first request holds the echo call; tables: its result is written without whitespace.
    assert model.requests[0][-1] == {"role": "tool", "tool_call_id": PREFETCH, "content": '{"value":"hi"}'}
    assert run.result.output == {"value": "hi"} and run.verdict.valid is True
    calls = [call["function_name"] for step in run.messages.steps for call in step["tool_calls"] or []]
    assert calls == ["echo", "submit"]


def test_plugin_agent_does_neither_unless_its_config_says_so(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    echo = Reply(content=None, tool_calls=[ToolCall(id="call-0", name="echo", arguments='{"value": "hi"}')])
    model = Scripted(echo, *_submits())
    run = _plugin_agent(tmp_path, monkeypatch, model, "", "")
    # The agent's first request holds no call, and it reads the echo as the tool wrote it.
    assert [message["role"] for message in model.requests[0]] == ["system", "user"]
    assert model.requests[1][-1] == {"role": "tool", "tool_call_id": "call-0", "content": '{"value": "hi"}'}
    assert run.verdict.valid is True
