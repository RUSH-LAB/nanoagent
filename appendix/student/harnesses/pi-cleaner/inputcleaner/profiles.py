"""One Profile per kind of input. A profile is data: what to drop, rewrite and merge for that input."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Profile:
    name: str
    unit: str = "line"  # line | sentence
    thread: bool = False  # rebuild a quoted email chain instead of applying the line rules (see thread.py)
    drop_blocks: tuple[str, ...] = ()  # multi-line regexes removed whole
    drop_after: str | None = None  # first matching line and everything after it
    drop_lines: tuple[str, ...] = ()  # lines matching any of these are removed
    strip: tuple[str, ...] = ()  # removed from inside lines (multi-line mode)
    replace: tuple[tuple[str, str], ...] = ()  # (regex, replacement), case-insensitive
    collapse_repeats: bool = False  # "I I need" -> "I need"
    key_strip: tuple[str, ...] = ()  # removed for duplicate comparison only
    exact: bool = False
    near: bool = False
    threshold: float = 0.85
    protect: frozenset[str] = field(default_factory=frozenset)
    merge_only: str | None = None  # only lines matching this (case-sensitive) may be merged
    adjacent: bool = False  # only merge a line into the one just before it
    keep_answers: bool = False  # keep a line under a question, even if drop_lines matches it
    keep_indent: bool = False  # leading spaces carry meaning (tracebacks)
    stamp: str | None = None  # a time in the line; a merged line also says when it was last seen
    all_times: bool = False  # list every time a merged line came, not only the last
    repeat_words: int = 0  # a line this long that was already sent is replaced by a short pointer


# never all capitals: "ER" is the emergency room
_FILLER = r"\b(?-i:[Uu]m+|[Uu]h+|[Ee]rm?|[Hh]mm+)\b[,.]?"
_CLOCK = r"\d\d:\d\d(?::\d\d)?"
_SENTENCE_LONG = r"(?:\S+\s+){4}\S"  # five words or more; "$10" or "In stock" under two headings stay twice
_TS = r"^\s*(?:\d{4}-\d\d-\d\dT?\s?)?\d\d:\d\d(?::\d\d)?Z?\s*"

PROFILES: dict[str, Profile] = {
    # ---- WeCare ----
    "handoff_log": Profile(
        "handoff_log",
        drop_lines=(r"\(resolved\)\s*$",),
        key_strip=(_TS,),
        exact=True,
        near=True,
        stamp=_CLOCK,
        all_times=True,  # a nurse needs to know each time a bed called
    ),
    # ---- generic ----
    "email_thread": Profile("email_thread", thread=True),
    "meeting_transcript": Profile(
        "meeting_transcript",
        drop_lines=(
            r"^(?:\[[\d:]+\]\s*)?(?:\w+:\s*)?(?:ok|okay|yeah|yep|right|cool|great|thanks|thank you|"
            r"sounds good|good morning|hi everyone|can you hear me\??)[.!]?\s*$",
        ),
        strip=(r"^\[\d\d:\d\d:\d\d\]\s*", _FILLER, r",\s*you know\s*,"),
        collapse_repeats=True,
        exact=True,
        adjacent=True,
        keep_answers=True,
    ),
    "ci_logs": Profile(
        "ci_logs",
        drop_lines=(r"^(?!.*(?:error|exception|fatal|warn|fail)).*\b(?-i:DEBUG)\b",),
        merge_only=r"\b(?:TRACE|DEBUG|INFO|WARN|ERROR|FATAL)\b|^\s*\[?\d{4}-\d\d-\d\d",
        keep_indent=True,
        stamp=_CLOCK,
        key_strip=(r"^\s*\d{4}-\d\d-\d\dT[\d:.]+Z?\s*",),
        exact=True,
        near=True,
        threshold=0.9,
    ),
    "web_page": Profile(
        "web_page",
        drop_lines=(
            r"^home \|[^|]*\|",  # a menu has several items
            r"^(?=.{0,60}$).*accept all cookies",
            r"^(?=.{0,80}$).*sign up for our newsletter",
            r"^sponsored:",
            r"^(?=.{0,80}$).*all rights reserved",
            r"^(?:share|tweet|follow us)(?:\s+(?:this|on|us)\b.{0,30})?$",
        ),
        merge_only=_SENTENCE_LONG,
        exact=True,
    ),
    "reviews": Profile(
        "reviews",
        exact=True,
        near=True,
        threshold=0.8,
    ),
    # a text game or other turn-by-turn tool: only long passages already sent are shortened
    "game_log": Profile("game_log", repeat_words=12),
}
WECARE = ["handoff_log"]
GENERIC = ["email_thread", "meeting_transcript", "ci_logs", "web_page", "reviews", "game_log"]
