"""Tests for finish_on_verified and reuse_plugin_sessions."""

from __future__ import annotations

import asyncio
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest
from starlette.testclient import TestClient

from nanoagent.core.agent import Agent, Reply, StopReason, ToolCall
from nanoagent.core.tool import Tool, ToolText
from nanoagent.plugin import install
from nanoagent.plugin.package import pack
from nanoagent.plugin.pool import active_pool
from nanoagent.runtime.config import load_config_args
from nanoagent.web.app import create_app
from nanoagent.web.config import WebConfig
from test_plugin import write_plugin

ROOT = Path(__file__).resolve().parents[1]
TOKEN = "efficiency-test-secret"


# --- agent loop ---


class Counting:
    """Calls ``tool`` on its first turn, then answers; counts its turns."""

    def __init__(self, tool: str) -> None:
        self.tool = tool
        self.turns = 0

    async def query(self, messages, tools, on_delta=None, **_):
        self.turns += 1
        if any(message["role"] == "tool" for message in messages):
            return Reply(content="restated the result")
        return Reply(content=None, tool_calls=[ToolCall("call-1", self.tool, "{}")])


class Settles(Tool):
    NAME = "settles"
    PARAMETERS = {"type": "object", "properties": {}}
    description = "returns a result that settles the request"

    def run(self) -> ToolText:
        return ToolText('{"ok": true}', final="done and checked")


class Informs(Tool):
    NAME = "informs"
    PARAMETERS = {"type": "object", "properties": {}}
    description = "returns a result the model still has to act on"

    def run(self) -> ToolText:
        return ToolText('{"ok": false}')


class Breaks(Tool):
    NAME = "breaks"
    PARAMETERS = {"type": "object", "properties": {}}
    description = "fails"

    def run(self) -> ToolText:
        raise RuntimeError("no")


def _run(tool: Tool) -> tuple[Any, Counting]:
    model = Counting(tool.NAME)
    result = asyncio.run(Agent(model, [tool], system_prompt="s").run("go"))
    return result, model


def test_a_final_tool_result_ends_the_run_without_another_model_turn() -> None:
    result, model = _run(Settles())
    assert model.turns == 1
    assert result.stop_reason is StopReason.ANSWER and result.answer == "done and checked"
    assert result.steps == 1 and [call["name"] for call in result.tool_calls] == ["settles"]
    # tool output is still recorded
    assert result.messages[-1] == {"role": "tool", "tool_call_id": "call-1", "content": '{"ok": true}'}


def test_a_result_without_final_or_an_error_goes_back_to_the_model() -> None:
    for tool in (Informs(), Breaks()):
        result, model = _run(tool)
        assert model.turns == 2 and result.answer == "restated the result"


# --- web app ---


class EchoChat:
    """Calls the echo task with ``value``, then answers; counts its turns."""

    def __init__(self) -> None:
        self.turns = 0
        self.value = "hi"

    async def query(self, messages, tools, on_delta=None, **_):
        self.turns += 1
        if any(message["role"] == "tool" for message in messages):
            return Reply(content="echoed")
        return Reply(content=None, tool_calls=[ToolCall("call-1", "echo", json.dumps({"value": self.value}))])


def _started(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, model: EchoChat, *overrides: str) -> TestClient:
    """Web app with the echo plugin packed (not installed yet)."""
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv("NANOAGENT_API_TOKEN", TOKEN)
    monkeypatch.setattr(install, "SYNC", ("true",))
    config = load_config_args(
        WebConfig,
        [
            "web_cfg=deploy/railway/nanoagent.yaml",
            "packages=[]",
            f"workspaces={tmp_path / 'workspaces'}",
            f"installs={tmp_path / 'installs'}",
            f"uv_cache={tmp_path / 'uv-cache'}",
            f"plugin_python={sys.executable}",
            "host=127.0.0.1",
            "sandbox=none",
            *overrides,
        ],
    )
    client = TestClient(create_app(config, plugin_model=model), headers={"Authorization": f"Bearer {TOKEN}"})
    write_plugin(tmp_path / "echo")
    client.data = pack(tmp_path / "echo")
    client.sha = hashlib.sha256(client.data).hexdigest()
    return client


def _install(client: TestClient) -> None:
    installed = client.put(f"/v1/installs/{client.sha}", content=client.data)
    assert installed.status_code == 200, installed.text


def _chat(client: TestClient, workspace: str = "alice") -> list[dict]:
    with client.stream("POST", f"/v1/workspaces/{workspace}/installs/{client.sha}/runs", json={"input": "echo hi"}) as response:
        assert response.status_code == 200
        return [json.loads(line[len("data: ") :]) for line in response.iter_lines() if line.startswith("data: ")]


def test_finish_on_verified_answers_from_the_verified_task_with_one_model_turn(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    model = EchoChat()
    with _started(tmp_path, monkeypatch, model, "finish_on_verified=true") as client:
        _install(client)
        events = _chat(client)
    done = events[-1]
    assert done["type"] == "done" and model.turns == 1
    assert done["answer"].startswith("Ran echo") and "passed its check" in done["answer"]
    [tool] = [event for event in events if event["type"] == "tool"]
    assert json.loads(tool["output"])["verdict"]["valid"] is True


def test_finish_on_verified_is_off_by_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    model = EchoChat()
    with _started(tmp_path, monkeypatch, model) as client:
        _install(client)
        events = _chat(client)
    assert model.turns == 2 and events[-1]["answer"] == "echoed"


def test_a_task_that_fails_still_goes_back_to_the_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    model = EchoChat()
    model.value = ""  # the echo plugin's input verifier refuses an empty value
    with _started(tmp_path, monkeypatch, model, "finish_on_verified=true") as client:
        _install(client)
        events = _chat(client)
    [tool] = [event for event in events if event["type"] == "tool"]
    assert tool["is_error"] and model.turns == 2 and events[-1]["answer"] == "echoed"


def test_reuse_plugin_sessions_launches_a_workspaces_plugin_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    model = EchoChat()
    with _started(tmp_path, monkeypatch, model, "reuse_plugin_sessions=true") as client:
        _install(client)
        pool = active_pool()
        assert pool is not None
        first, second = _chat(client), _chat(client)
        other = _chat(client, "bob")
        for events in (first, second, other):
            [tool] = [event for event in events if event["type"] == "tool"]
            assert json.loads(tool["output"])["verdict"]["valid"] is True
        # alice: launch, then reuse. The echo plugin keeps state, so the reused call fails the
        # output check and falls back to a fresh process. bob gets his own process.
        assert (pool.reuses, pool.fallbacks, pool.launches) == (1, 1, 3)
    assert active_pool() is None


def test_without_reuse_there_is_no_pool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with _started(tmp_path, monkeypatch, EchoChat()) as client:
        _install(client)
        assert active_pool() is None
        _chat(client)
