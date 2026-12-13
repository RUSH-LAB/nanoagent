"""A case's write-ahead log, read strictly from the form the person has it in: a log dump, a JSON-lines log, a
spreadsheet's CSV export or a homework problem's table, each into the same records."""

import csv
import io
import json
import re
from dataclasses import dataclass, field


@dataclass
class Record:
    lsn: int
    kind: str  # update, clr, commit, abort, end, begin_checkpoint or end_checkpoint
    xid: str | None = None
    prev: int | None = None
    page: str | None = None
    before: int | None = None  # an update's value before
    after: int | None = None  # an update's value after, or the value a CLR restores
    undo_next: int | None = None
    xacts: dict[str, tuple[str, int]] = field(default_factory=dict)  # an end checkpoint's {xid: (status, lastLSN)}
    dirty: dict[str, int] = field(default_factory=dict)  # an end checkpoint's {page: recLSN}


KINDS = {"update", "clr", "commit", "abort", "end", "begin_checkpoint", "end_checkpoint"}
STATUSES = {"running", "committed", "aborting"}
NAME = {"T": re.compile(r"T\d+"), "P": re.compile(r"P\d+")}


def name(text, letter):
    if not NAME[letter].fullmatch(text):
        raise ValueError(f"{text!r} is no {'transaction' if letter == 'T' else 'page'} name")
    return text


def lsn_or_none(text, nones):
    return None if text in nones else int(text)


def record(lsn, kind, xid=None, prev=None, page=None, before=None, after=None, undo_next=None, xacts=None, dirty=None):
    """One record, with exactly the fields its kind has."""
    if kind not in KINDS:
        raise ValueError(f"LSN {lsn}: unknown record kind {kind!r}")
    checkpoint = kind.endswith("checkpoint")
    if checkpoint != (xid is None) or checkpoint and prev is not None:
        raise ValueError(f"LSN {lsn}: a {kind} record {'has no' if checkpoint else 'names its'} transaction")
    if (page is not None) != (kind in ("update", "clr")) or (before is not None) != (kind == "update") or (after is not None) != (kind in ("update", "clr")):
        raise ValueError(f"LSN {lsn}: a {kind} record has the wrong fields")
    if undo_next is not None and kind != "clr":
        raise ValueError(f"LSN {lsn}: only a CLR has an undoNextLSN")
    if (xacts is not None or dirty is not None) and kind != "end_checkpoint":
        raise ValueError(f"LSN {lsn}: only an end checkpoint holds tables")
    for status, _ in (xacts or {}).values():
        if status not in STATUSES:
            raise ValueError(f"LSN {lsn}: unknown transaction status {status!r}")
    return Record(lsn, kind, xid and name(xid, "T"), prev, page and name(page, "P"), before, after, undo_next, xacts or {}, dirty or {})


def table(text, pattern, empty):
    """Entries of a checkpoint table written as ``pattern`` matches separated by ``;`` or ``,``, or ``empty``."""
    text = text.strip()
    if text in empty:
        return []
    entries = [entry.strip() for entry in re.split(r"[;,](?![^(]*\))", text) if entry.strip()]
    matches = [re.fullmatch(pattern, entry) for entry in entries]
    if not all(matches):
        raise ValueError(f"cannot read the checkpoint table {text!r}")
    return [match.groups() for match in matches]


DUMP_KINDS = {"UPDATE": "update", "CLR": "clr", "COMMIT": "commit", "ABORT": "abort", "END": "end", "CKPT_BEGIN": "begin_checkpoint", "CKPT_END": "end_checkpoint"}


def read_dump(text):
    """minidb's logdump: a column header line starting with LSN, then one record per line; a CKPT_END line is
    followed by its tables on lines starting xact: and dpt:."""
    lines = text.splitlines()
    start = next(at for at, line in enumerate(lines) if line.split()[:1] == ["LSN"]) + 1
    records = []
    for line in lines[start:]:
        fields = line.split()
        if not fields or set(line.strip()) <= set("-=") or line.strip().startswith("--"):
            continue
        if fields[0] == "xact:":
            entries = table(line.split(":", 1)[1], r"(T\d+) (running|committed|aborting) last=(\d+)", {"none"})
            records[-1].xacts = {xid: (status, int(last)) for xid, status, last in entries}
            continue
        if fields[0] == "dpt:":
            records[-1].dirty = {page: int(rec) for page, rec in table(line.split(":", 1)[1], r"(P\d+) rec=(\d+)", {"none"})}
            continue
        lsn, prev, xid, kind = int(fields[0]), lsn_or_none(fields[1], {"-"}), None if fields[2] == "-" else fields[2], DUMP_KINDS[fields[3]]
        rest = fields[4:]
        if kind == "update":
            page, before, after = rest
            records.append(record(lsn, kind, xid, prev, page, int(before), int(after)))
        elif kind == "clr":
            page, dash, after, undo_next = rest
            if dash != "-":
                raise ValueError(f"LSN {lsn}: a CLR has no value before")
            records.append(record(lsn, kind, xid, prev, page, None, int(after), lsn_or_none(undo_next, {"-"})))
        else:
            if rest:
                raise ValueError(f"LSN {lsn}: unexpected fields {rest}")
            records.append(record(lsn, kind, xid, prev, xacts={} if kind == "end_checkpoint" else None, dirty={} if kind == "end_checkpoint" else None))
    return records


def read_jsonl(text):
    """A storage engine's JSON-lines log, one object per record."""
    keys = {"lsn", "type", "txn", "prev_lsn", "page", "old", "new", "undo_next_lsn", "txn_table", "dirty_pages"}
    records = []
    for line in text.splitlines():
        if not line.strip():
            continue
        value = json.loads(line)
        if set(value) - keys:
            raise ValueError(f"unknown keys {sorted(set(value) - keys)} in {line!r}")
        kind = value["type"]
        xacts = {entry["txn"]: (entry["status"], entry["last_lsn"]) for entry in value["txn_table"]} if "txn_table" in value else None
        dirty = {entry["page"]: entry["rec_lsn"] for entry in value["dirty_pages"]} if "dirty_pages" in value else None
        if kind == "end_checkpoint" and (xacts is None or dirty is None):
            raise ValueError(f"LSN {value['lsn']}: an end checkpoint without its tables")
        records.append(record(value["lsn"], kind, value.get("txn"), value.get("prev_lsn"), value.get("page"), value.get("old"),
                              value.get("new"), value.get("undo_next_lsn"), xacts, dirty))
    return records


def read_csv(text):
    """A spreadsheet's CSV export: lsn, prev_lsn, txn, type, page, old_value, new_value, undo_next, txn_table and
    dirty_pages, with empty cells where a field does not apply."""
    rows = list(csv.DictReader(io.StringIO(text.lstrip("﻿"))))
    columns = ["lsn", "prev_lsn", "txn", "type", "page", "old_value", "new_value", "undo_next", "txn_table", "dirty_pages"]
    if not rows or list(rows[0]) != columns:
        raise ValueError(f"the CSV's columns must be {columns}")
    records = []
    for row in rows:
        cell = {key: value.strip() for key, value in row.items()}
        kind = cell["type"]

        def number(key, cell=cell):
            return int(cell[key]) if cell[key] else None

        xacts = dirty = None
        if kind == "end_checkpoint":
            xacts = {xid: (status, int(last)) for xid, status, last in table(cell["txn_table"], r"(T\d+) (running|committed|aborting) (\d+)", {""})}
            dirty = {page: int(rec) for page, rec in table(cell["dirty_pages"], r"(P\d+) (\d+)", {""})}
        elif cell["txn_table"] or cell["dirty_pages"]:
            raise ValueError(f"LSN {cell['lsn']}: only an end checkpoint holds tables")
        records.append(record(int(cell["lsn"]), kind, cell["txn"] or None, number("prev_lsn"), cell["page"] or None, number("old_value"),
                              number("new_value"), number("undo_next"), xacts, dirty))
    return records


HOMEWORK = [
    (re.compile(r"update (P\d+): (-?\d+) to (-?\d+)"), "update"),
    (re.compile(r"CLR for (P\d+): restore (-?\d+), undoNextLSN (\d+|--)"), "clr"),
    (re.compile(r"(commit|abort|end|begin_checkpoint|end_checkpoint)"), None),
]


def read_homework(text):
    """A problem set's log table: a header line starting with LSN, then a line per record (LSN, prevLSN, transaction,
    the record in words), an end_checkpoint followed by indented lines giving its transaction table and dirty page
    table; the table ends at the first blank line."""
    lines = text.splitlines()
    start = next(at for at, line in enumerate(lines) if line.split()[:1] == ["LSN"]) + 1
    records = []
    for line in lines[start:]:
        if not line.strip():
            if records:
                break
            continue
        if line[0].isspace() and records and records[-1].kind == "end_checkpoint":
            label, _, body = line.strip().partition(":")
            if label == "transaction table":
                records[-1].xacts = {xid: (status, int(last)) for xid, status, last in table(body, r"(T\d+) \((running|committed|aborting), lastLSN (\d+)\)", {"(empty)"})}
            elif label == "dirty page table":
                records[-1].dirty = {page: int(rec) for page, rec in table(body, r"(P\d+) \(recLSN (\d+)\)", {"(empty)"})}
            else:
                raise ValueError(f"cannot read {line!r}")
            continue
        match = re.fullmatch(r"\s*(\d+)\s+(\d+|--)\s+(T\d+|--)\s+(.+?)\s*", line)
        if not match:
            raise ValueError(f"cannot read the log line {line!r}")
        lsn, prev, xid, said = int(match[1]), lsn_or_none(match[2], {"--"}), None if match[3] == "--" else match[3], match[4]
        for pattern, kind in HOMEWORK:
            found = pattern.fullmatch(said)
            if found:
                break
        else:
            raise ValueError(f"LSN {lsn}: cannot read the record {said!r}")
        if kind == "update":
            records.append(record(lsn, kind, xid, prev, found[1], int(found[2]), int(found[3])))
        elif kind == "clr":
            records.append(record(lsn, kind, xid, prev, found[1], None, int(found[2]), lsn_or_none(found[3], {"--"})))
        else:
            kind = found[1]
            records.append(record(lsn, kind, xid, prev, xacts={} if kind == "end_checkpoint" else None, dirty={} if kind == "end_checkpoint" else None))
    return records


READERS = {"dump": read_dump, "jsonl": read_jsonl, "csv": read_csv, "homework": read_homework}


def read_log(path, form):
    return READERS[form](path.read_text(encoding="utf-8"))
