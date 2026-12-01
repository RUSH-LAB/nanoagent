"""Read once, then recall (nanoagent.core.recall): a large JSON tool result is shown in full once,
then folded to the records the next reply named, and the recall tool shows any of it again."""

from __future__ import annotations

import asyncio
import copy
import json

from nanoagent.core.agent import Agent, Reply, ToolCall
from nanoagent.core.recall import FOLD_MIN_CHARS, FOLD_SHARE, records
from nanoagent.core.tool import Tool

LINES = {"lines": [{"move": f"m{index:02d}x", "seq": 1000 + index, "mate": index == 7} for index in range(100)], "more": False}
FULL = json.dumps(LINES)


class Lines(Tool):
    """Give the lines."""

    NAME = "lines"
    PARAMETERS = {"type": "object", "properties": {"moves": {"type": "array", "items": {"type": "string"}}}}

    def run(self, moves: list[str] | None = None) -> str:
        return FULL


class Script:
    """Replies in turn with the given replies, keeping a copy of every request it was sent."""

    def __init__(self, replies: list[Reply]) -> None:
        self.replies = replies
        self.requests: list[list[dict]] = []
        self.tools: list[str] = []

    async def query(self, messages, tools, **_):
        self.requests.append(copy.deepcopy(messages))
        self.tools = [tool["function"]["name"] for tool in tools]
        return self.replies[len(self.requests) - 1]


def _call(id: str, name: str, arguments: dict) -> ToolCall:
    return ToolCall(id, name, json.dumps(arguments))


def _results(request: list[dict]) -> list[str]:
    return [message["content"] for message in request if message["role"] == "tool"]


def _run(replies: list[Reply], *, recall: bool = True) -> Script:
    script = Script(replies)
    asyncio.run(Agent(script, [Lines()], system_prompt="s", max_steps=5, recall=recall).run("go"))
    return script


def test_records_are_list_elements_and_long_texts() -> None:
    assert list(records(LINES)) == [f"lines[{index}]" for index in range(100)]
    found = records({"task": {"seed": 7}, "specification": "x" * 300, "files": {".github/ci.yml": "y" * 250}, "note": "short"})
    assert list(found) == ["specification", 'files[".github/ci.yml"]']


def test_a_result_is_shown_in_full_once_then_folded_to_what_the_reply_named() -> None:
    assert len(FULL) >= FOLD_MIN_CHARS
    script = _run(
        [
            Reply(content=None, tool_calls=[_call("c1", "lines", {})]),
            # Names line 7 by its seq in the reasoning; seq 1007 is in that record only.
            Reply(content=None, reasoning="Only seq 1007 mates.", tool_calls=[_call("c2", "lines", {})]),
            Reply(content=None, tool_calls=[_call("c3", "recall", {"result": "r1", "records": ["lines[3]", "m09x", "zzz"]})]),
            Reply(content="done"),
        ]
    )
    assert "recall" in script.tools
    assert _results(script.requests[1]) == [FULL]  # read once, in full
    folded, newest = _results(script.requests[2])
    assert newest == FULL
    assert folded.startswith("[r1: the full lines result was shown to you once and is folded here to its fields and the records your reply named.")
    assert 'lines[7] = {"move": "m07x", "seq": 1007, "mate": true}' in folded
    assert "lines: 100 records with fields mate, move, seq; 1 shown, 99 folded" in folded
    assert "more = false" in folded
    assert "m06x" not in folded and len(folded) < len(FULL) / 2
    # A folded result keeps its view; the result the third request read is folded in the fourth.
    first, second, recalled = _results(script.requests[3])
    assert first == folded and second.startswith("[r2: the full lines result")
    assert json.loads(recalled) == {
        "result": "r1",
        "records": [{"at": "lines[3]", "record": LINES["lines"][3]}, {"at": "lines[9]", "record": LINES["lines"][9]}],
        "more": 0,
        "not_found": ["zzz"],
    }


def test_a_view_keeps_what_the_reply_has_yet_to_act_on_and_what_it_acted_on_within_its_share() -> None:
    # The reasoning names lines 0 to 49; the call passes lines 0 to 39 on, so their own result tells
    # what came of them: lines 40 to 49 are all kept, lines 0 to 39 only while they fit.
    every = " ".join(str(1000 + index) for index in range(50))
    script = _run(
        [
            Reply(content=None, tool_calls=[_call("c1", "lines", {})]),
            Reply(content=None, reasoning=every, tool_calls=[_call("c2", "lines", {"moves": [f"m{index:02d}x" for index in range(40)]})]),
            Reply(content="done"),
        ]
    )
    folded = _results(script.requests[2])[0]
    shown = [line.split(" = ")[0] for line in folded.splitlines() if line.startswith("lines[")]
    acted = [at for at in shown if int(at[6:-1]) < 40]
    assert [at for at in shown if at not in acted] == [f"lines[{index}]" for index in range(40, 50)]
    assert acted and acted == [f"lines[{index}]" for index in range(40 - len(acted), 40)]  # passed last, kept first
    assert sum(len(f"{at} = {json.dumps(LINES['lines'][int(at[6:-1])])}") + 1 for at in acted) <= len(FULL) * FOLD_SHARE
    assert folded.splitlines()[-1] == "passed to your tool calls, folded: " + ", ".join(f"lines[{index}]" for index in range(40 - len(acted)))


def test_recall_shows_a_result_in_full_again_and_names_an_unknown_one() -> None:
    script = _run(
        [
            Reply(content=None, tool_calls=[_call("c1", "lines", {})]),
            Reply(content=None, tool_calls=[_call("c2", "recall", {"result": "r1"}), _call("c3", "recall", {"result": "r9"})]),
            Reply(content="done"),
        ]
    )
    assert _results(script.requests[2])[1:] == [FULL, "Error: ValueError: no result 'r9'; the results you can recall are: r1"]


class Text(Tool):
    """Give a long text that is not JSON."""

    NAME = "text"
    PARAMETERS = {"type": "object", "properties": {}}

    def run(self) -> str:
        return "[not json] " + "x" * 5000


def test_text_and_short_results_are_never_folded() -> None:
    script = Script(
        [
            Reply(content=None, tool_calls=[_call("c1", "text", {}), _call("c2", "recall", {"result": "r1"})]),
            Reply(content=None, tool_calls=[_call("c3", "text", {})]),
            Reply(content="done"),
        ]
    )
    asyncio.run(Agent(script, [Text()], system_prompt="s", max_steps=5, recall=True).run("go"))
    text, refused, again = _results(script.requests[2])
    assert text == again == "[not json] " + "x" * 5000
    assert refused == "Error: ValueError: no result 'r1'; the results you can recall are: none yet"


def test_without_recall_every_result_is_sent_in_full() -> None:
    script = _run(
        [
            Reply(content=None, tool_calls=[_call("c1", "lines", {})]),
            Reply(content=None, reasoning="Only seq 1007 mates.", tool_calls=[_call("c2", "lines", {})]),
            Reply(content="done"),
        ],
        recall=False,
    )
    assert "recall" not in script.tools
    assert _results(script.requests[2]) == [FULL] * 2
