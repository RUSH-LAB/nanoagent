"""Duplicate removal in two passes. Pass 1 is exact (a hash lookup, no false positives). Pass 2 merges
near-duplicates by Jaccard similarity, but only if the two say the same words in the same order once harmless
ones ("the", "thanks") are set aside. Similarity alone cannot tell "chest pain" from "no chest pain", "left" from
"right", or who paid whom."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from dataclasses import dataclass, field

# words in any script, a sign before a number, and symbols that change a meaning ($ € £ % < > = emoji)
_TOK = re.compile(r"(?<!\w)[+-](?=\d)|\w+(?:[.,:/'-]\w+)*|[^\w\s.,;:!'\"()\[\]{}*_~|#-]")
HARMLESS = frozenset("a an the thanks please really very".split())
NEGATIONS = frozenset("no not never none nothing nobody nor neither without denies denied deny cannot absent negative".split())


def tokens(text: str) -> list[str]:
    return _TOK.findall(text.lower().replace("\u2019", "'"))


def critical(toks: list[str], protect: frozenset[str]) -> frozenset[str]:
    """Tokens whose change changes the meaning: anything with a digit, negations, protected words."""
    return frozenset(t for t in toks if any(c.isdigit() for c in t) or t in NEGATIONS or t.endswith("n't") or t in protect)


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    return len(a & b) / len(a | b) if a or b else 1.0


@dataclass
class Unit:
    text: str
    words: frozenset[str]
    crit: frozenset[str]
    content: tuple[str, ...] = ()  # the words that must match, in order
    count: int = 1
    last: str = ""  # the latest line merged into this one, as written
    merged: list[str] = field(default_factory=list)


_PRIME = (1 << 61) - 1


def _h(token: str) -> int:
    return int.from_bytes(hashlib.blake2b(token.encode(), digest_size=8).digest(), "little")


def _signature(words: frozenset[str], perms: int) -> list[int]:
    hs = [_h(w) for w in words] or [0]
    return [min((a * x + b) % _PRIME for x in hs) for a, b in _COEFFS[:perms]]


_COEFFS = [(2 * i + 3, 7 * i + 11) for i in range(64)]


def dedup(
    items: list[tuple[str, str]],
    *,
    exact: bool,
    near: bool,
    threshold: float,
    protect: frozenset[str],
    guards: bool = True,
    adjacent: bool = False,  # merge a line only into the one just before it
    mergeable: Callable[[str], bool] | None = None,  # lines it rejects are always kept as they are
    min_words: int = 3,
    lsh_above: int = 5000,  # measured: pairwise is faster below roughly this many lines
) -> list[Unit]:
    """items are (text to keep, text to compare). Returns kept units in first-seen order with counts."""
    kept: list[Unit] = []
    seen: dict[str, Unit] = {}
    bands, rows = 16, 4
    buckets: dict[tuple[int, tuple[int, ...]], list[int]] = {}
    use_lsh = near and len(items) > lsh_above
    for text, key in items:
        toks = tokens(key)
        words = frozenset(toks)
        digest = " ".join(key.casefold().split()).rstrip(" .!")
        if mergeable and not mergeable(text):
            kept.append(Unit(text, words, frozenset()))
            continue
        if exact and digest in seen and (not adjacent or seen[digest] is kept[-1]):
            seen[digest].count += 1
            seen[digest].last = text
            seen[digest].merged.append(text)
            continue
        crit = critical(toks, protect) if guards else frozenset()
        content = tuple(t for t in toks if t not in HARMLESS or t in protect) if guards else ()
        unit = Unit(text, words, crit, content)
        if near and len(words) >= min_words:
            sig = _signature(words, bands * rows) if use_lsh else []
            if use_lsh:
                cand_ids: set[int] = set()
                for b in range(bands):
                    cand_ids.update(buckets.get((b, tuple(sig[b * rows : (b + 1) * rows])), ()))
                cands = [kept[i] for i in sorted(cand_ids)]
            else:
                cands = kept[-1:] if adjacent else kept
            match = next(
                (
                    k
                    for k in cands
                    if len(k.words) >= min_words
                    and k.crit == crit
                    and k.content == content
                    and min(len(k.words), len(words)) / max(len(k.words), len(words)) >= threshold
                    and jaccard(k.words, words) >= threshold
                ),
                None,
            )
            if match:
                match.count += 1
                match.last = text
                match.merged.append(text)
                if len(words) > len(match.words):  # keep the fuller wording, in the first one's position
                    match.text, match.words = unit.text, words
                if exact:
                    seen[digest] = match
                continue
            if use_lsh:
                for b in range(bands):
                    buckets.setdefault((b, tuple(sig[b * rows : (b + 1) * rows])), []).append(len(kept))
        kept.append(unit)
        if exact:
            seen[digest] = unit
    return kept
