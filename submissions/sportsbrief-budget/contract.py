"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_PACKING = "pin_packing"
    LIST_SNIPPETS = "list_snippets"


class Task(Enum):
    PACK_BRIEFING = "pack-briefing"
    LIST_SNIPPETS = "list-snippets"


class Briefing(Enum):
    MORNING_BRIEF = "morning-brief"
    LATE_NIGHT = "late-night"
    WEEKEND = "weekend"


BRIEFING = "One of the bundled sets of candidate snippets: morning-brief, late-night or weekend"
BUDGET = "The most tokens the chosen snippets may hold together, 0 to 10000"
SNIPPET_ID = "A snippet's id as the briefing lists it, e.g. s04"
TOKENS = "The snippet's size in tokens: its whitespace-separated words"


@dataclass
class BudgetInput(Output):
    briefing: Annotated[Briefing, BRIEFING]
    budget_tokens: Annotated[int, BUDGET]


@dataclass
class Snippet(Output):
    id: Annotated[str, SNIPPET_ID]
    importance: Annotated[int, "How much the snippet is worth in the brief, 1 (least) to 10 (most)"]
    tokens: Annotated[int, TOKENS]
    text: Annotated[str, "The snippet"]


@dataclass
class PackingOutput(Output):
    briefing: Annotated[Briefing, "The task's briefing, as given"]
    budget_tokens: Annotated[int, "The task's budget, as given"]
    selected: Annotated[list[str], "The ids of the chosen snippets, each once, in id order; [] for none"]
    total_tokens: Annotated[int, "The chosen snippets' tokens added up, at most the budget"]
    total_importance: Annotated[int, "The chosen snippets' importance added up: the most any selection within the budget can reach"]


@dataclass
class PinPackingOutput(Output):
    briefing: Annotated[Briefing, BRIEFING]
    budget_tokens: Annotated[int, BUDGET]
    pinned_at: Annotated[str, "When the answer key was pinned, a UTC time YYYY-MM-DDTHH:MM:SSZ: a receipt written earlier is another run's"]
    briefing_sha256: Annotated[str, "sha256 of the briefing's snippets, canonical JSON"]
    snippets: Annotated[list[Snippet], "Every snippet of the briefing, in id order"]
    best_importance: Annotated[int, "The most importance any selection within the budget reaches"]
    best_tokens: Annotated[int, "The fewest tokens a selection reaching best_importance holds"]
    best_selection: Annotated[list[str], "One best selection: best_importance with best_tokens, the first in id order among those"]


@dataclass
class SnippetsInput(Output):
    briefing: Annotated[Briefing, BRIEFING]


@dataclass
class SnippetsOutput(Output):
    briefing: Annotated[Briefing, BRIEFING]
    briefing_sha256: Annotated[str, "sha256 of the briefing's snippets, canonical JSON"]
    snippets: Annotated[list[Snippet], "Every snippet of the briefing, in id order, with its importance and tokens"]


TOOLS = {
    Tool.PIN_PACKING: (BudgetInput, PinPackingOutput),
    Tool.LIST_SNIPPETS: (SnippetsInput, SnippetsOutput),
}
TASKS = {
    Task.PACK_BRIEFING: (BudgetInput, PackingOutput),
    Task.LIST_SNIPPETS: (SnippetsInput, SnippetsOutput),
}
