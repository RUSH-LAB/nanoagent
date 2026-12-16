"""clean(): drop blocks and lines, tidy words, then remove duplicates. Code only: no model call, no network.

Fail-safe: if cleaning would leave nothing, the original text is returned."""

from __future__ import annotations

import re
import string
from dataclasses import dataclass, field

from .dedup import Unit, dedup
from .html import from_html
from .profiles import PROFILES, Profile
from .thread import rebuild, unaccounted

_ZERO_WIDTH = re.compile(r"[\u200b\u200c\u200d\ufeff]")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_REPEAT = re.compile(r"\b([A-Za-z']+)(?:,?\s+\1\b)+", re.I)


@dataclass
class Result:
    raw: str
    text: str
    removed: list[tuple[str, str]] = field(default_factory=list)  # (reason, what), so every drop is auditable
    merged: int = 0
    fell_back: bool = False
    lost: list[str] = field(default_factory=list)  # email lines the rebuild check could not account for


def _once_said(m: re.Match[str]) -> str:
    """One copy of a repeated word, unless the repeat means something: a number, "had had", or a name."""
    said = re.findall(r"[A-Za-z0-9']+", m.group(0))
    name = m.group(1) != "I" and all(word[0].isupper() for word in said)
    if name or m.group(1).lower() in ("had", "that") or any(c.isdigit() for c in m.group(0)):
        return m.group(0)
    return m.group(1)


def _squeeze(s: str) -> str:
    return re.sub(r"[^\S\n]+", " ", s).strip()  # any kind of space, including non-breaking


def _indent(line: str, p: Profile) -> str:
    return line[: len(line) - len(line.lstrip())] if p.keep_indent else ""


def _counted(k: Unit, p: Profile) -> str:
    """A kept line with how often it came, and when it last did if that differs from the time it shows."""
    if k.count == 1:
        return k.text
    note = f"x{k.count}"
    if p.stamp and p.all_times:
        first = re.search(p.stamp, k.text)
        later = [m.group(0) for line in k.merged if (m := re.search(p.stamp, line))]
        if first and any(t != first.group(0) for t in later):
            note += f", also {' '.join(later)}"
    elif p.stamp and (last := re.search(p.stamp, k.last)):
        first = re.search(p.stamp, k.text)
        if not first or first.group(0) != last.group(0):
            note += f", last {last.group(0)}"
    return f"{k.text} ({note})"


def clean_session(steps: list[str], profile: Profile | str) -> list[Result]:
    """Clean the turns one model sees in order, so a profile with repeat_words can point back to earlier turns."""
    seen: set[str] = set()
    return [clean(step, profile, seen=seen) for step in steps]


def clean(
    raw: str,
    profile: Profile | str,
    guards: bool = True,
    support_domains: tuple[str, ...] = (),
    seen: set[str] | None = None,  # long lines already sent (see clean_session)
) -> Result:
    p = PROFILES[profile] if isinstance(profile, str) else profile
    res = Result(raw, raw)
    if not raw.strip():
        return res
    text = _ZERO_WIDTH.sub("", raw.replace("\r\n", "\n"))
    if p.thread:
        text = from_html(text)
        try:
            res.text, res.removed = rebuild(text, support_domains)
        except RecursionError:  # quoted hundreds of levels deep: send it as it is
            res.fell_back = True
            return res
        res.lost = unaccounted(text, res.text, res.removed)
        if not res.text or res.lost:  # better to send too much than to lose a line
            res.text, res.fell_back = raw, True
        return res
    for pat in p.drop_blocks:
        for m in re.finditer(pat, text, re.M | re.I):
            res.removed.append(("block", m.group(0)[:80]))
        text = re.sub(pat, "", text, flags=re.M | re.I)
    lines: list[str] = []
    cut = False
    asked = False  # the line before this one was a question
    for line in text.split("\n"):
        if cut:
            res.removed.append(("after", line[:80]))
        elif p.drop_after and re.search(p.drop_after, _squeeze(line), re.I):
            cut = True
            res.removed.append(("after", line[:80]))
        elif not (p.keep_answers and asked) and any(re.search(d, _squeeze(line), re.I) for d in p.drop_lines):
            res.removed.append(("line", line[:80]))
            asked = False
        else:
            lines.append(line)
            if line.strip():
                asked = line.rstrip().endswith("?")
    units = [_indent(ln, p) + _squeeze(ln) for ln in lines if ln.strip()]
    if p.unit == "sentence":
        units = [s for u in units for s in _SENTENCE.split(u) if s.strip()]
    items: list[tuple[str, str]] = []
    for u in units:
        for pat in p.strip:
            u = re.sub(pat, "", u, flags=re.I | re.M)
        for pat, rep in p.replace:
            u = re.sub(pat, rep, u, flags=re.I)
        if p.collapse_repeats:
            u = _REPEAT.sub(_once_said, u)
        u = _indent(u, p) + _squeeze(u)
        if not u.strip(string.punctuation + " "):  # rules and bullets only; emoji and other scripts are content
            res.removed.append(("punctuation", u[:80]))
            continue
        key = u
        for pat in p.key_strip:
            key = re.sub(pat, "", key, flags=re.I)
        items.append((u, key))
    if p.exact or p.near:
        mergeable = (lambda u: bool(re.search(p.merge_only or "", u))) if p.merge_only else None
        kept = dedup(
            items,
            exact=p.exact,
            near=p.near,
            threshold=p.threshold,
            protect=p.protect,
            guards=guards,
            adjacent=p.adjacent,
            mergeable=mergeable,
        )
        res.merged = len(items) - len(kept)
        res.removed += [("merged", text[:80]) for k in kept for text in k.merged]
        out = [_counted(k, p) for k in kept]
    else:
        out = [u for u, _ in items]
    if p.repeat_words:
        seen = set() if seen is None else seen
        for n, line in enumerate(out):
            words = line.split()
            if len(words) < p.repeat_words:
                continue
            if line in seen:
                res.removed.append(("repeat", line[:80]))
                out[n] = f"(same as before: {' '.join(words[:6])} ...)"
            seen.add(line)
    res.text = ("\n" if p.unit == "line" else " ").join(out)
    if not res.text.strip():
        res.text, res.fell_back = raw, True
    return res
