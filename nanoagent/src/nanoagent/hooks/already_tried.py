"""An already-tried memory for web agents: skip a (page state, action) pair that was already taken.

A browsing agent often repeats itself: it presses a button that already failed, or follows a
link it already followed and walks in a loop. Each repeat costs a model turn and puts a full
page back into the context. This hook keeps a record of every (page state, action) the agent
has taken and, before a tool call, short-circuits one it has already taken: the tool does not
run, and the agent gets one short line instead of the page.

What it stores
    A key ``"<state id>|<action label>"`` per action taken. The state id comes from the page the
    action was taken on, canonicalized so that the same page seen with a different ad, clock,
    session id or URL counts as the same state:

    - ``key: simhash`` (default): a 64-bit SimHash of the page's text; a fingerprint within
      ``threshold`` bits of one seen before takes that state's id.
    - ``key: raw``: SHA-256 of the page's exact text, so any noise makes a new state (ablation).

    The keys go into ``memory``:

    - ``bloom`` (default): a Bloom filter of ``bits`` bits and ``hashes`` hash functions. Its size
      is fixed however long the task runs, it can be saved and merged (``persist``), and it never
      misses a pair that was taken; it can wrongly report one that was not (a false positive).

    With ``persist``, the filter and the state fingerprints are saved to that file after every
    action and loaded when the next run on the same task starts, so a retry knows what earlier
    attempts did. From earlier attempts only failures count: an action that failed then is
    skipped now, while one that worked then may well be the way forward and is not.
    - ``exact``: a Python set, which never errs (the control for the Bloom filter's errors).

Where it runs
    ``after_tool`` reads every page a page tool returns (``page_tools``) to learn which state each
    URL shows, and records the pair after the action tool (``act_tool``) runs. ``before_tool``
    checks the pair before the action tool runs. It sees only what the agent has already seen.

What the agent sees
    Two things, both only when the memory has something to say, so a task with nothing to repeat
    costs nothing extra:

    - ``annotate`` (default on): before each model turn, ``before_llm`` checks every action label
      of each page that arrived since the last turn against the memory (one membership query per
      label; a Bloom filter needs no listing of its keys) and, if any were already taken, adds one
      line naming them and which of them failed. This saves the step a repeat would cost, which
      matters under a tight step budget such as RUSH Lab's default of 6.
    - ``block`` (default on): a repeat the agent asks for anyway is not run; the agent gets one
      line, flagged as a tool error. A false positive must not trap the agent, so the block is
      soft: the same call made again right after it goes through (counted as an override).

Settings come from the hook's YAML (see ``nanoagent/configs/hooks``); ``make(**settings)``
returns the hook object. All counts are kept in the run's ``ctx.state["already_tried"]``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PREFIX = "[already-tried memory]"
SIMHASH_BITS = 64


def simhash(text: str) -> int:
    """64-bit SimHash: each whitespace token has weight 1 and its hash is its SHA-256's first 8 bytes."""
    weights = [0] * SIMHASH_BITS
    for word in text.split():
        value = int.from_bytes(hashlib.sha256(word.encode()).digest()[:8], "big")
        for bit in range(SIMHASH_BITS):
            weights[bit] += 1 if value >> bit & 1 else -1
    return sum(1 << bit for bit in range(SIMHASH_BITS) if weights[bit] > 0)


class BloomFilter:
    """A Bloom filter of ``bits`` bits; key bit i is SHA-256("<i>:<key>") mod bits, for i < hashes."""

    def __init__(self, bits: int, hashes: int, value: int = 0) -> None:
        if bits < 8 or hashes < 1:
            raise ValueError("a Bloom filter needs at least 8 bits and 1 hash function")
        self.bits, self.hashes, self.value = bits, hashes, value

    def positions(self, key: str) -> list[int]:
        return [
            int.from_bytes(hashlib.sha256(f"{index}:{key}".encode()).digest()[:8], "big") % self.bits
            for index in range(self.hashes)
        ]

    def add(self, key: str) -> None:
        for bit in self.positions(key):
            self.value |= 1 << bit

    def __contains__(self, key: str) -> bool:
        return all(self.value >> bit & 1 for bit in self.positions(key))

    def fill(self) -> float:
        """The share of bits that are set."""
        return bin(self.value).count("1") / self.bits


class ExactSet:
    def __init__(self) -> None:
        self.keys: set[str] = set()

    def add(self, key: str) -> None:
        self.keys.add(key)

    def __contains__(self, key: str) -> bool:
        return key in self.keys


def page_of(output: str | None) -> dict[str, Any] | None:
    """The page a tool returned: the ``page`` object of its JSON output, if it has one."""
    if not output:
        return None
    try:
        value = json.loads(output)
    except (json.JSONDecodeError, TypeError):
        return None
    page = value.get("page") if isinstance(value, dict) else None
    return page if isinstance(page, dict) and isinstance(page.get("url"), str) else None


def _status(output: str | None) -> str | None:
    try:
        value = json.loads(output or "")
    except (json.JSONDecodeError, TypeError):
        return None
    return value.get("status") if isinstance(value, dict) else None


def page_text(page: dict[str, Any]) -> str:
    """A page's state text: its title, lines and actions (its URL is left out)."""
    parts = [str(page.get("title", ""))]
    parts += [str(line) for line in page.get("lines", [])]
    parts += [str(action) for action in page.get("actions", [])]
    return "\n".join(parts)


class AlreadyTried:
    def __init__(
        self,
        memory: str = "bloom",
        bits: int = 1024,
        hashes: int = 4,
        key: str = "simhash",
        threshold: int = 15,
        act_tool: str = "act",
        page_tools: list[str] | None = None,
        url_field: str = "url",
        action_field: str = "action",
        persist: str | None = None,
        annotate: bool = True,
        block: bool = True,
    ) -> None:
        if memory not in ("bloom", "exact"):
            raise ValueError("memory must be bloom or exact")
        if key not in ("simhash", "raw"):
            raise ValueError("key must be simhash or raw")
        if memory == "exact" and persist:
            raise ValueError("only a Bloom filter memory can persist")
        self.memory, self.bits, self.hashes, self.key = memory, int(bits), int(hashes), key
        self.threshold, self.act_tool = int(threshold), act_tool
        self.page_tools = list(page_tools) if page_tools is not None else ["start", act_tool]
        self.url_field, self.action_field, self.persist = url_field, action_field, persist
        self.annotate, self.block = bool(annotate), bool(block)

    # ---- per-run state ----------------------------------------------------------------------

    def _state(self, ctx: Any) -> dict[str, Any]:
        state = ctx.state.get("already_tried")
        if state is None:
            if self.memory == "bloom":
                store: BloomFilter | ExactSet = BloomFilter(self.bits, self.hashes)
            else:
                store = ExactSet()
            past, states = None, []
            if self.persist and Path(self.persist).is_file():
                saved = json.loads(Path(self.persist).read_text())
                if (saved["bits"], saved["hashes"]) != (self.bits, self.hashes):
                    raise ValueError(f"{self.persist} holds a filter of other bits or hashes")
                past = BloomFilter(self.bits, self.hashes, int(saved["value"], 16))
                states = [(int(fingerprint, 16), sid) for fingerprint, sid in saved["states"]]
            state = ctx.state["already_tried"] = {
                "store": store,  # this run's pairs
                "past": past,  # earlier runs' pairs (persist), or None
                "states": states,  # canonical states: (fingerprint, id), earlier runs' first
                "url_state": {},  # url -> state id
                "url_title": {},
                "refused": None,  # the (url, action) refused on the last action call
                "blocked": 0,
                "overrides": 0,
                "recorded": 0,
                "skipped_unknown_url": 0,
                "arrived": [],  # (title, state id, actions) of pages seen since the last model turn
                "notes": 0,
            }
        return state

    def _state_id(self, state: dict[str, Any], page: dict[str, Any]) -> str:
        text = page_text(page)
        if self.key == "raw":
            return hashlib.sha256(text.encode()).hexdigest()[:16]
        print_ = simhash(text)
        for seen, sid in state["states"]:
            if bin(seen ^ print_).count("1") <= self.threshold:
                return sid
        sid = f"s{len(state['states'])}"
        state["states"].append((print_, sid))
        return sid

    def _save(self, state: dict[str, Any]) -> None:
        if self.persist and isinstance(state["store"], BloomFilter):
            # The union of two Bloom filters of one size is the filter of both runs' keys.
            value = state["store"].value | (state["past"].value if state["past"] is not None else 0)
            states = [[hex(fingerprint), sid] for fingerprint, sid in state["states"]]
            Path(self.persist).write_text(json.dumps({"bits": self.bits, "hashes": self.hashes, "value": hex(value), "states": states}))

    def _known(self, state: dict[str, Any], sid: str, action: str) -> str | None:
        """"taken" if this run took the pair, "failed before" if an earlier run failed at it, else None."""
        if f"{sid}|{action}" in state["store"]:
            return "taken"
        if state["past"] is not None and f"{sid}|{action}|failed" in state["past"]:
            return "failed before"
        return None

    # ---- triggers ---------------------------------------------------------------------------

    def session_start(self, ctx: Any) -> None:
        self._state(ctx)

    def before_llm(self, ctx: Any) -> str | None:
        if not self.annotate:
            return None
        state = self._state(ctx)
        arrived, state["arrived"] = state["arrived"], []
        parts, done = [], set()
        for title, sid, actions in arrived:
            if sid in done:
                continue
            done.add(sid)
            store = state["store"]
            known = {action: self._known(state, sid, action) for action in actions}
            tried = [action for action in actions if known[action] is not None]
            if not tried:
                continue
            named = ", ".join(
                f"{action!r} (failed in an earlier attempt)" if known[action] == "failed before"
                else f"{action!r} (failed)" if f"{sid}|{action}|failed" in store
                else repr(action)
                for action in tried
            )
            parts.append(f"on the page {title!r}, the memory reports these actions as already taken: {named}")
        if not parts:
            return None
        state["notes"] += 1
        return f"{PREFIX} " + "; ".join(parts) + ". Taking them again repeats work already done; prefer an action not taken yet."

    def before_tool(self, ctx: Any) -> str | None:
        if ctx.tool_name != self.act_tool or not self.block:
            return None
        state = self._state(ctx)
        url, action = ctx.tool_input.get(self.url_field), ctx.tool_input.get(self.action_field)
        sid = state["url_state"].get(url)
        if sid is None or not isinstance(action, str):
            state["skipped_unknown_url"] += 1
            return None
        known = self._known(state, sid, action)
        if known is None:
            state["refused"] = None
            return None
        if state["refused"] == (url, action):  # the agent insists: let it through
            state["refused"] = None
            state["overrides"] += 1
            return None
        state["refused"] = (url, action)
        state["blocked"] += 1
        title = state["url_title"].get(url, "this page")
        when = "failed in an earlier attempt at this task" if known == "failed before" else "was already taken earlier in this task"
        return (
            f"{PREFIX} Not run: the memory reports that the action {action!r} on the page {title!r} "
            f"{when}, so taking it again would repeat that work. "
            "Choose a different action, or act on another page's url. "
            "If you are sure you need it again, make the same call once more."
        )

    def after_tool(self, ctx: Any) -> None:
        state = self._state(ctx)
        if ctx.tool_name == self.act_tool and not (ctx.tool_output or "").startswith(PREFIX):
            url, action = ctx.tool_input.get(self.url_field), ctx.tool_input.get(self.action_field)
            sid = state["url_state"].get(url)
            if sid is not None and isinstance(action, str):
                state["store"].add(f"{sid}|{action}")
                if ctx.is_error or _status(ctx.tool_output) == "error":
                    state["store"].add(f"{sid}|{action}|failed")
                state["recorded"] += 1
                self._save(state)
        if ctx.tool_name in self.page_tools:
            page = page_of(ctx.tool_output)
            if page is not None:
                sid = self._state_id(state, page)
                state["url_state"][page["url"]] = sid
                state["url_title"][page["url"]] = str(page.get("title", ""))
                actions = [str(action) for action in page.get("actions", [])]
                state["arrived"].append((str(page.get("title", "")), sid, actions))


def make(**settings: Any) -> AlreadyTried:
    return AlreadyTried(**settings)
