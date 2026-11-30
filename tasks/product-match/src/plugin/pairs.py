"""The two tools: read a batch's offer pairs (what the model sees), and pin its answer key (what it never sees)."""

from __future__ import annotations

from pathlib import Path

from contract import BatchInput, Key, Offer, Pair, PairsOutput, PinOutput, Slot
from plugin import wdc

SLOTS = list(Slot)


def read_pairs(given: BatchInput, workspace: Path) -> PairsOutput:
    _, records = wdc.batch(given.batch)
    pairs = [
        Pair(
            slot=slot,
            left=Offer(**record.left),
            right=Offer(**record.right),
            title_overlap=wdc.title_overlap(record.left["title"], record.right["title"]),
        )
        for slot, record in zip(SLOTS, records, strict=True)
    ]
    return PairsOutput(batch=given.batch, pairs=pairs)


def pin_pairs(given: BatchInput, workspace: Path) -> PinOutput:
    digest, records = wdc.batch(given.batch)
    keys = [Key(slot=slot, pair_id=record.pair_id, same=record.same) for slot, record in zip(SLOTS, records, strict=True)]
    return PinOutput(batch=given.batch, source_sha256=digest, keys=keys)
