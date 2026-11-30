"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_PAIRS = "pin_pairs"
    READ_PAIRS = "read_pairs"


class Task(Enum):
    MATCH_PAIRS = "match-pairs"


class Slot(Enum):
    P01 = "p01"
    P02 = "p02"
    P03 = "p03"
    P04 = "p04"
    P05 = "p05"
    P06 = "p06"
    P07 = "p07"
    P08 = "p08"
    P09 = "p09"
    P10 = "p10"


BATCH = "Which batch of 10 offer pairs to check, from 0 to 389; every batch is fixed and mixes same and different products"
SLOT = "The pair's place in its batch, p01 to p10"


@dataclass
class BatchInput(Output):
    batch: Annotated[int, BATCH]


@dataclass
class Offer(Output):
    title: Annotated[str, "The offer's title as the web shop wrote it"]
    brand: Annotated[str | None, "The brand the shop gave, or null when it gave none"]
    price: Annotated[str | None, "The price as the shop wrote it, or null when it gave none"]
    description: Annotated[str | None, "The start of the shop's description, at most 300 characters, or null"]


@dataclass
class Pair(Output):
    slot: Annotated[Slot, SLOT]
    left: Annotated[Offer, "One shop's offer"]
    right: Annotated[Offer, "Another shop's offer"]
    title_overlap: Annotated[
        float, "Share of distinct title words the two titles have in common (Jaccard, 0 to 1, 2 decimals): a hint, not a verdict"
    ]


@dataclass
class PairsOutput(Output):
    batch: Annotated[int, "The batch number, as asked"]
    pairs: Annotated[list[Pair], "The batch's 10 pairs, in slot order"]


@dataclass
class Key(Output):
    slot: Annotated[Slot, SLOT]
    pair_id: Annotated[str, "The gold standard's id of the pair: the two offers' ids joined by #"]
    same: Annotated[bool, "Whether the gold standard says both offers are the same product"]


@dataclass
class PinOutput(Output):
    batch: Annotated[int, "The batch number, as asked"]
    source_sha256: Annotated[str, "SHA-256 of the gold standard file the key was read from"]
    keys: Annotated[list[Key], "The batch's answer key, one entry per slot, in slot order"]


# The ten pairs are answered in three groups: the decide runner asks each nested level in a request
# of its own, so each request weighs 3 or 4 pairs instead of all 10, which ran past the 2,048-token
# reply limit while the model was still comparing.
class FirstSlot(Enum):
    P01 = "p01"
    P02 = "p02"
    P03 = "p03"
    P04 = "p04"


class SecondSlot(Enum):
    P05 = "p05"
    P06 = "p06"
    P07 = "p07"


class ThirdSlot(Enum):
    P08 = "p08"
    P09 = "p09"
    P10 = "p10"


SAME = "The slots of the pairs among these whose two offers are the same product; empty when none is"


@dataclass
class FirstGroup(Output):
    same: Annotated[list[FirstSlot], SAME]


@dataclass
class SecondGroup(Output):
    same: Annotated[list[SecondSlot], SAME]


@dataclass
class ThirdGroup(Output):
    same: Annotated[list[ThirdSlot], SAME]


@dataclass
class MatchOutput(Output):
    batch: Annotated[int, "The batch number, as given"]
    p01_p04: Annotated[FirstGroup, "Pairs p01 to p04"]
    p05_p07: Annotated[SecondGroup, "Pairs p05 to p07"]
    p08_p10: Annotated[ThirdGroup, "Pairs p08 to p10"]


TOOLS = {
    Tool.PIN_PAIRS: (BatchInput, PinOutput),
    Tool.READ_PAIRS: (BatchInput, PairsOutput),
}
TASKS = {Task.MATCH_PAIRS: (BatchInput, MatchOutput)}
