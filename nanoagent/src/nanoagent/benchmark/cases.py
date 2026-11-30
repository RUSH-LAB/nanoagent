"""A plugin task's cases, and pinning a case's right answer with the task's reference tool."""

import json
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nanoagent.plugin.runtime import call_tool_async


@dataclass
class Refusal:
    """A case to refuse: its input, and text the pinning tool's error holds when it rejects it."""

    arguments: dict[str, Any]
    reference_error: str


@dataclass
class CaseSet:
    """One task of one plugin, and its inputs: to answer, and to refuse."""

    plugin: str
    task: str
    # What a coding agent is told that the task's input does not say: its universe and data source.
    context: str
    answer: list[dict[str, Any]]
    refuse: list[Refusal]

    def case(self, id: str) -> tuple[dict[str, Any], Refusal | None]:
        """The input of case ``id`` (<plugin>-<n>, the inputs to answer first), and its refusal when it
        is a case to refuse."""
        inputs = [(arguments, None) for arguments in self.answer] + [(refusal.arguments, refusal) for refusal in self.refuse]
        ids = [f"{self.plugin}-{index:02d}" for index in range(1, len(inputs) + 1)]
        if id not in ids:
            raise ValueError(f"{self.plugin}'s cases are {ids[0]} to {ids[-1]}, not {id}")
        return inputs[ids.index(id)]


def reference_tool(task) -> str | None:
    """The tool that pins the task's right answer, as its manifest says: its reference tool; for a
    tool task without one, its one tool; None for an agent task without one, whose verifier judges
    with reference None. A decide task without a reference tool cannot be pinned."""
    if task.reference is not None:
        return task.reference
    match task.runner:
        case "tool":
            [tool] = task.tools
            return tool
        case "agent":
            return None
    raise ValueError(f"task {task.id!r}: the benchmark cannot pin a {task.runner} task without a reference tool")


async def pin(
    manifest, tool: str | None, arguments: dict[str, Any], refusal: Refusal | None, timeout: float
) -> tuple[dict[str, Any] | None, str | None]:
    """``tool``'s answer to a case to answer, or its rejection of a case to refuse, which must hold
    the text the cases file names; (None, None) for a task with no tool to pin it."""
    if tool is None:
        return None, None
    with tempfile.TemporaryDirectory() as scratch:
        try:
            output = await call_tool_async(manifest, tool, arguments, workspace=Path(scratch), timeout=timeout)
        # A tool's own failure, or the plugin's input verification refusing the input.
        except (RuntimeError, ValueError) as error:
            if refusal is None:
                raise RuntimeError(f"{tool} could not answer {json.dumps(arguments)}, a case to answer: {error}") from error
            if refusal.reference_error not in str(error):
                raise RuntimeError(f"{tool} rejected {json.dumps(arguments)} without {refusal.reference_error!r}: {error}") from error
            return None, str(error)
    if refusal is not None:
        raise RuntimeError(f"{tool} answered {json.dumps(arguments)}, a case to refuse")
    return output, None
