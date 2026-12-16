"""`reasoning_history` caps the reasoning traces a request replays, and leaves the transcript whole."""

import asyncio

from nanoagent.core.agent import Agent, Reply, ToolCall
from nanoagent.core.messages import keep_recent_reasoning
from nanoagent.core.tool import Tool


def _transcript():
    return [
        {"role": "system", "content": "s"},
        {"role": "user", "content": "u"},
        {"role": "assistant", "content": None, "reasoning_content": "r1", "tool_calls": []},
        {"role": "tool", "tool_call_id": "1", "content": "t1"},
        {"role": "assistant", "content": None, "reasoning_content": "r2", "tool_calls": []},
        {"role": "tool", "tool_call_id": "2", "content": "t2"},
    ]


def test_keeps_only_the_latest_traces():
    messages = _transcript()
    assert [m.get("reasoning_content") for m in keep_recent_reasoning(messages, 1)] == [None, None, None, None, "r2", None]
    assert all("reasoning_content" not in m for m in keep_recent_reasoning(messages, 0))
    assert keep_recent_reasoning(messages, 5) == messages
    # The transcript is not touched.
    assert messages == _transcript()


class _Echo(Tool):
    """Echo."""

    NAME = "echo"
    PARAMETERS = {"type": "object", "properties": {}}

    def run(self, **_):
        return "ok"


class _Model:
    """Calls echo twice, then answers; records what each request carried."""

    def __init__(self):
        self.seen = []

    async def query(self, messages, tools, **_):
        self.seen.append([m.get("reasoning_content") for m in messages if m["role"] == "assistant"])
        step = len(self.seen)
        if step <= 2:
            return Reply(content=None, reasoning=f"r{step}", tool_calls=[ToolCall(id=str(step), name="echo", arguments="{}")])
        return Reply(content="done", reasoning=f"r{step}")


def _run(reasoning_history):
    model = _Model()
    agent = Agent(model, [_Echo()], system_prompt="s", max_steps=5, reasoning_history=reasoning_history)
    result = asyncio.run(agent.run("go"))
    return model.seen, result


def test_default_replays_every_trace():
    seen, _ = _run(None)
    assert seen == [[], ["r1"], ["r1", "r2"]]


def test_cap_applies_to_requests_only():
    seen, result = _run(1)
    assert seen == [[], ["r1"], [None, "r2"]]
    assert [m.get("reasoning_content") for m in result.messages if m["role"] == "assistant"][:2] == ["r1", "r2"]
