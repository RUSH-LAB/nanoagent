"""Tool results that are JSON, written for the model with each key once.

A plugin tool's result is ``json.dumps`` of its output, and a list of records repeats every key
on every row. :func:`tabulate` writes the same value without insignificant whitespace and each
list of same-keyed objects as one table::

    {"columns": [key, ...], "null_columns": [key, ...], "rows": [[value, ...], ...]}

``columns`` are the keys that are not null in every row, in order, each row holds one object's
values for them in that order, and ``null_columns`` (left out when empty) names the keys that
are null in every row. Cells are written the same way, so tables nest. A result with a table
starts with :data:`LEGEND` on a line of its own, which is all the model is told about the form.
"""

from __future__ import annotations

import json
from typing import Any

LEGEND = (
    'Note: in this result, {"columns":["a","b"],"rows":[[1,2],[3,4]]} stands for [{"a":1,"b":2},{"a":3,"b":4}]; '
    'each key in "null_columns" is null in every row.'
)
_MAX_DEPTH = 64  # a value that nests objects or lists deeper than this gets no tables


def tabulate(text: str) -> str:
    """``text`` with its lists of objects as tables, or ``text`` itself when it is not the
    ``json.dumps`` of an object or list. The result is never longer than the compact JSON. A
    value that already holds an object with ``columns`` and ``rows`` gets no tables, so a table
    always reads back as the list it was; neither does a value nested more than 64 levels deep."""
    try:
        value = json.loads(text)
        if not isinstance(value, (dict, list)) or json.dumps(value) != text:
            return text
        compact = _dumps(value)
    except (ValueError, RecursionError):  # not JSON, or nested past what json reads and writes
        return text
    if _plain(value):
        return compact
    tabled = f"{LEGEND}\n{_write(value)}"
    return tabled if len(tabled) < len(compact) else compact


def _dumps(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"))


def _plain(value: Any) -> bool:
    """Whether ``value`` gets no tables: it holds an object with ``columns`` and ``rows`` of its
    own, or nests deeper than :data:`_MAX_DEPTH`."""
    todo = [(value, 1)]
    while todo:
        item, depth = todo.pop()
        if not isinstance(item, (dict, list)):
            continue
        if depth > _MAX_DEPTH or (isinstance(item, dict) and {"columns", "rows"} <= item.keys()):
            return True
        todo.extend((child, depth + 1) for child in (item.values() if isinstance(item, dict) else item))
    return False


def _write(value: Any) -> str:
    """``value`` as compact JSON, each list of records as a table where that is shorter."""
    if isinstance(value, dict):
        return "{" + ",".join([f"{json.dumps(key)}:{_write(item)}" for key, item in value.items()]) + "}"
    if not isinstance(value, list):
        return json.dumps(value)
    keys = _keys(value)
    if keys is None:
        return "[" + ",".join([_write(item) for item in value]) + "]"
    # Each cell is written once, for the list and for the table it may become.
    cells = [[_write(item[key]) for key in keys] for item in value]
    names = [json.dumps(key) for key in keys]
    listed = "[" + ",".join(["{" + ",".join([f"{name}:{cell}" for name, cell in zip(names, row)]) + "}" for row in cells]) + "]"
    table = _table(keys, cells)
    return table if len(table) < len(listed) else listed


def _keys(items: list[Any]) -> list[str] | None:
    """The keys of ``items`` when they are records: two or more objects with the same keys in the
    same order."""
    if len(items) < 2 or not all(isinstance(item, dict) for item in items):
        return None
    keys = list(items[0])
    return keys if keys and all(list(item) == keys for item in items) else None


def _table(keys: list[str], cells: list[list[str]]) -> str:
    """The records with the values ``cells``, a row each, under ``keys`` as one table."""
    null = {index for index in range(len(keys)) if all(row[index] == "null" for row in cells)}
    head = f'"columns":{_dumps([key for index, key in enumerate(keys) if index not in null])},'
    if null:
        head += f'"null_columns":{_dumps([key for index, key in enumerate(keys) if index in null])},'
    rows = ",".join(["[" + ",".join([cell for index, cell in enumerate(row) if index not in null]) + "]" for row in cells])
    return "{" + head + '"rows":[' + rows + "]}"
