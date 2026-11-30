"""The packing rules: pure functions of a briefing's snippets, shared by the tools and the verifier.

verifier/rules.py is a byte-for-byte copy of this file (tests/test_rules.py enforces it), so the
verifier re-derives every token count and the best reachable importance with the very code the
tools used, importing only pure standard-library modules. Values are plain JSON values here.
"""

import hashlib
import itertools
import json
import re

SNIPPET_ID = re.compile(r"^s[0-9]{2}$")
MIN_IMPORTANCE, MAX_IMPORTANCE = 1, 10
MIN_BUDGET, MAX_BUDGET = 0, 10000
MAX_SNIPPETS = 12  # every subset of a briefing is tried: 4096 at most
RECEIPTS = "budget"  # list_snippets records what it read under <workspace>/budget/<briefing>.json
# sha256 of each bundled briefing's canonical JSON (src/plugin/data.py); tests/test_data.py keeps them current.
DATA_SHA256 = {
    "morning-brief": "41101b149e503ccbd552603c7881fa7b5f2c0fc105c9042c1bfee718be653f58",
    "late-night": "e96972b2045af16a030eb869949bf68ce7455a79fea29d9e4d751e8a04bb5431",
    "weekend": "5bf37b70a5530f157e159e67e037902ea8c56ee8edd6f540e685ff185917e9de",
}

STAMP = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z$")  # a UTC time, comparable as text


def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year, month):
    if month == 2:
        return 29 if is_leap(year) else 28
    return 30 if month in (4, 6, 9, 11) else 31


def stamp_problem(text):
    """Why ``text`` is not a UTC time YYYY-MM-DDTHH:MM:SSZ, or None. Such times compare as text."""
    found = STAMP.fullmatch(text) if isinstance(text, str) else None
    if not found:
        return f"{text!r} is not a UTC time YYYY-MM-DDTHH:MM:SSZ"
    year, month, day, hour, minute, second = (int(part) for part in found.groups())
    if not 1 <= month <= 12 or not 1 <= day <= days_in_month(year, month):
        return f"{text!r} is not a calendar day"
    if hour > 23 or minute > 59 or second > 59:
        return f"{text!r} is not a time of day"
    return None


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def tokens(text):
    """A snippet's size: its whitespace-separated words."""
    return len(text.split())


def sized(snippets):
    """The snippets (id, importance, text) with their tokens, in id order."""
    return [
        {"id": snippet["id"], "importance": snippet["importance"], "tokens": tokens(snippet["text"]), "text": snippet["text"]}
        for snippet in sorted(snippets, key=lambda snippet: snippet["id"])
    ]


def best(snippets, budget):
    """``(importance, tokens, ids)`` of the best selection of the sized ``snippets`` within ``budget``:
    the most importance, then the fewest tokens, then the first id list in sorted order."""
    by_id = {snippet["id"]: snippet for snippet in snippets}
    ids = sorted(by_id)
    found = (0, 0, [])
    for size in range(1, len(ids) + 1):
        for chosen in itertools.combinations(ids, size):
            used = sum(by_id[name]["tokens"] for name in chosen)
            if used > budget:
                continue
            worth = sum(by_id[name]["importance"] for name in chosen)
            if (worth, -used, [-ord(char) for char in ",".join(chosen)]) > (found[0], -found[1], [-ord(char) for char in ",".join(found[2])]):
                found = (worth, used, list(chosen))
    return found


def briefing_problem(name, snippets):
    """What is wrong with ``snippets`` (sized) as the bundled briefing ``name``, or None."""
    if name not in DATA_SHA256:
        return f"{name!r} is not a bundled briefing"
    if not snippets:
        return "the briefing holds no snippet"
    if len(snippets) > MAX_SNIPPETS:
        return f"the briefing holds more than {MAX_SNIPPETS} snippets"
    ids = [snippet["id"] for snippet in snippets]
    if len(set(ids)) != len(ids):
        return "a snippet id appears twice"
    if ids != sorted(ids):
        return "the snippets are not in id order"
    for snippet in snippets:
        if not SNIPPET_ID.fullmatch(snippet["id"]):
            return f"{snippet['id']!r} is not a snippet id (s followed by two digits)"
        if not MIN_IMPORTANCE <= snippet["importance"] <= MAX_IMPORTANCE:
            return f"{snippet['id']}'s importance is not {MIN_IMPORTANCE} to {MAX_IMPORTANCE}"
        if snippet["tokens"] != tokens(snippet["text"]) or snippet["tokens"] < 1:
            return f"{snippet['id']}'s tokens are not its words"
    if sha256(snippets) != DATA_SHA256[name]:
        return f"the snippets are not the bundled briefing {name}: sha256 {sha256(snippets)} instead of {DATA_SHA256[name]}"
    return None
