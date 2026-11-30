"""The plugin's catalog, read from its own data file: which instances are offered, with the digests
and limits the build pipeline recorded. Pure reads through pathlib."""

import json
from functools import lru_cache
from pathlib import Path

from . import ids

CATALOG = Path(__file__).resolve().parents[1] / "src" / "plugin" / "data" / "catalog.json"


@lru_cache(maxsize=1)
def catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def offered():
    return catalog().get("offered", {})


def rejected_reasons():
    return {key: value.get("detail", "") for key, value in catalog().get("rejected", {}).items()}


def problem(text):
    """Why ``text`` names no offered instance, or None."""
    return ids.problem(text, offered(), rejected_reasons())


def entry(text):
    """The catalog entry of the offered instance ``text`` names, or None."""
    if problem(text):
        return None
    return offered()[ids.canonical(text)]
