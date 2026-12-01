"""Read once, then recall: a large tool result is shown to the model in full once, then folded.

The loop re-sends the whole transcript on every request, so a tool result costs its full size again
on every later request, read or not. With ``recall`` on (:class:`~nanoagent.core.agent.Agent`), each
tool result that is a JSON object or array of at least :data:`FOLD_MIN_CHARS` characters gets an id
(r1, r2, ...). The model reads it in full in the next request. Once that request's reply is in, the
result's message is replaced, for every later request, by a folded view:

* its fields that are not records, as they were;
* every record that reply named in its reasoning or text but passed to no tool: one it has yet to act
  on, and a provider may not send its reasoning back, so the result is its only copy;
* the records that reply passed to a tool, the one passed last first, while they fill at most
  :data:`FOLD_SHARE` of the result's length: the call's own result tells what came of them (those
  left out are listed by address);
* for each list of records, how many there are, their fields and how many are folded; for each long
  text, its length.

A view no shorter than the result is not used: the result stays in full.

A record is an element of a list that holds objects or lists (``lines[3]``), or a string longer
than :data:`LONG_TEXT` characters outside such a list (``specification``). A reply names a record
when it contains one of the record's distinctive values: a string of 3 or more characters, or a
number with 2 or more digits, found in at most 2 records of the result.

A result is folded once and never again, so its view is the same in every later request and the
provider's prompt cache keeps it. The :class:`Recall` tool shows a result in full again, or any of
its records by address or by text it contains.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Iterator
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

from nanoagent.core.tool import Tool

RECALL = "recall"
FOLD_MIN_CHARS = 4000  # a shorter result is shown in full every time: folding it saves little
FOLD_SHARE = 0.25  # the records passed to tools that a folded view keeps fill at most this share of the result
LONG_TEXT = 200  # a longer string outside a list of records is a record of its own
MAX_RECALLED = 30  # records one recall call returns at most; it says how many more it found
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def address(path: str, key: str | int) -> str:
    """The address of ``key`` inside the value at ``path``: ``lines[3]``, ``task.seed``, ``files[".github/ci.yml"]``."""
    if isinstance(key, int):
        return f"{path}[{key}]"
    if _IDENTIFIER.fullmatch(key):
        return f"{path}.{key}" if path else key
    return f"{path}[{json.dumps(key)}]"


def _holds_records(value: Any) -> bool:
    return isinstance(value, list) and any(isinstance(item, (dict, list)) for item in value)


def records(value: Any, path: str = "") -> dict[str, Any]:
    """Every record in ``value``, by address, in order."""
    found: dict[str, Any] = {}
    if isinstance(value, dict):
        for key, item in value.items():
            found |= records(item, address(path, key))
    elif _holds_records(value):
        for index, item in enumerate(value):
            found[address(path, index)] = item
    elif isinstance(value, str) and len(value) > LONG_TEXT:
        found[path] = value
    return found


def _leaves(value: Any) -> Iterator[str | int | float]:
    if isinstance(value, dict):
        for item in value.values():
            yield from _leaves(item)
    elif isinstance(value, list):
        for item in value:
            yield from _leaves(item)
    elif isinstance(value, str) or (isinstance(value, (int, float)) and not isinstance(value, bool)):
        yield value


def _telling(value: str | int | float) -> bool:
    if isinstance(value, str):
        return len(value) >= 3
    return sum(char.isdigit() for char in str(value)) >= 2


def distinctive(found: dict[str, Any]) -> dict[str, set[str | int | float]]:
    """Each record's distinctive values: its telling leaves that occur in at most 2 of the records."""
    own = {at: {leaf for leaf in _leaves(record) if _telling(leaf)} for at, record in found.items()}
    counts = Counter(leaf for leaves in own.values() for leaf in leaves)
    return {at: {leaf for leaf in leaves if counts[leaf] <= 2} for at, leaves in own.items()}


def last_said(value: str | int | float, text: str) -> int:
    """Where ``text`` last says ``value``, or -1. A number counts only whole: 34 is not in 134 or 345."""
    if isinstance(value, str):
        return text.rfind(value)
    found = list(re.finditer(rf"(?<![\d.]){re.escape(str(value))}(?![\d])", text))
    return found[-1].start() if found else -1


def named(result: Result, reply: dict[str, Any]) -> tuple[list[str], list[str]]:
    """The records of ``result`` that the assistant message ``reply`` names: those it named only in
    its reasoning or text, in record order, and those it passed to a tool, the one passed last first."""
    words = "\n".join([reply.get("reasoning_content") or "", reply.get("content") or ""])
    calls = "\n".join(call["function"]["arguments"] or "" for call in reply.get("tool_calls") or [])
    pending: list[str] = []
    acted: dict[str, int] = {}
    for at, values in distinctive(result.records).items():
        passed = max((last_said(value, calls) for value in values), default=-1)
        if passed >= 0:
            acted[at] = passed
        elif any(last_said(value, words) >= 0 for value in values):
            pending.append(at)
    return pending, sorted(acted, key=lambda at: -acted[at])


@dataclass
class Result:
    """One tool result that can be folded: its id, the tool, its value and its records."""

    id: str
    tool: str
    value: Any
    records: dict[str, Any]
    message: dict[str, Any]  # its role="tool" message in the transcript, folded in place
    folded: bool = False

    def view(self, pending: list[str], acted: list[str], budget: int) -> str:
        """The folded view: the fields, every record in ``pending``, and the records in ``acted``, in
        that order, while their lines fill at most ``budget`` characters (the rest listed by address)."""
        shown = set(pending)
        size = 0
        for at in acted:
            line = len(f"{at} = {json.dumps(self.records[at])}\n")
            if size + line <= budget:
                shown.add(at)
                size += line
        lines = [
            f"[{self.id}: the full {self.tool} result was shown to you once and is folded here to its fields and the "
            f'records your reply named. {RECALL}(result="{self.id}") shows it in full again; {RECALL}(result="{self.id}", '
            "records=[...]) shows records by address or by text they contain.]"
        ]
        self._view(self.value, "", shown, lines)
        left = [at for at in self.records if at in acted and at not in shown]
        if left:
            lines.append(f"passed to your tool calls, folded: {', '.join(left)}")
        return "\n".join(lines)

    def _view(self, value: Any, path: str, shown: set[str], lines: list[str]) -> None:
        if isinstance(value, dict) and value:
            for key, item in value.items():
                self._view(item, address(path, key), shown, lines)
        elif _holds_records(value):
            kept = [index for index in range(len(value)) if address(path, index) in shown]
            fields = sorted({key for item in value if isinstance(item, dict) for key in item})
            with_fields = f" with fields {', '.join(fields)}" if fields else ""
            lines.append(f"{path or 'result'}: {len(value)} records{with_fields}; {len(kept)} shown, {len(value) - len(kept)} folded")
            lines += [f"{address(path, index)} = {json.dumps(value[index])}" for index in kept]
        elif isinstance(value, str) and len(value) > LONG_TEXT and path not in shown:
            lines.append(f"{path}: text of {len(value)} characters, folded")
        else:
            lines.append(f"{path or 'result'} = {json.dumps(value)}")


@dataclass
class Folds:
    """One run's foldable tool results. The loop calls :meth:`step` once a step's tool results are
    in the transcript; :class:`Recall` reads it through :data:`current`."""

    results: dict[str, Result] = field(default_factory=dict)

    def step(self, reply: dict[str, Any], tool_messages: list[dict[str, Any]], tools: dict[str, str]) -> None:
        """Fold every result the request before ``reply`` showed in full, keeping what ``reply`` named;
        then take in this step's ``tool_messages`` (``tools`` maps each call id to its tool)."""
        for result in self.results.values():
            if not result.folded:
                full = result.message["content"]
                view = result.view(*named(result, reply), int(len(full) * FOLD_SHARE))
                # A view no shorter than the result (fields alone can be most of it) saves nothing.
                if len(view) < len(full):
                    result.message["content"] = view
                result.folded = True
        for message in tool_messages:
            content = message["content"]
            if len(content) < FOLD_MIN_CHARS:
                continue
            # Only JSON has records to keep or fold; any other text is shown in full every time.
            try:
                value = json.loads(content)
            except json.JSONDecodeError:
                continue
            found = records(value) if isinstance(value, (dict, list)) else {}
            if found:
                id = f"r{len(self.results) + 1}"
                self.results[id] = Result(id, tools[message["tool_call_id"]], value, found, message)

    def recall(self, id: str, wanted: list[str]) -> str:
        """Result ``id`` in full when ``wanted`` is empty; otherwise its records that ``wanted`` asks
        for, each item a record's address or text to find in records (ignoring case)."""
        result = self.results.get(id)
        if result is None:
            ids = ", ".join(self.results) or "none yet"
            raise ValueError(f"no result {id!r}; the results you can recall are: {ids}")
        if not wanted:
            return json.dumps(result.value)
        chosen: list[str] = []
        not_found: list[str] = []
        for item in wanted:
            if item in result.records:
                hits = [item]
            else:
                needle = item.lower()
                hits = [at for at, record in result.records.items() if needle in (record if isinstance(record, str) else json.dumps(record)).lower()]
            if not hits:
                not_found.append(item)
            chosen += [at for at in hits if at not in chosen]
        shown = chosen[:MAX_RECALLED]
        return json.dumps(
            {
                "result": id,
                "records": [{"at": at, "record": result.records[at]} for at in shown],
                "more": len(chosen) - len(shown),
                "not_found": not_found,
            }
        )


# The run in progress's folds, set by Agent.run when recall is on: the Agent itself is shared
# across concurrent runs, so its per-run state cannot live on it or on its tools.
current: ContextVar[Folds | None] = ContextVar("current_folds", default=None)


class Recall(Tool):
    """Show records of a folded tool result again."""

    # Its spec is sent with every request, so it says only this; each folded view says how to call it.
    NAME = RECALL
    PARAMETERS = {
        "type": "object",
        "properties": {"result": {"type": "string"}, "records": {"type": "array", "items": {"type": "string"}}},
        "required": ["result"],
        "additionalProperties": False,
    }

    def run(self, result: str, records: list[str] | None = None) -> str:
        folds = current.get()
        if folds is None:
            raise RuntimeError(f"{RECALL} works only inside an agent run with recall on")
        return folds.recall(result, records or [])
