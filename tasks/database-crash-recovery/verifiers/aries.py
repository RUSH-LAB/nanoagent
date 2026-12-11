"""ARIES restart recovery of a case's log, as the skill states it, written as the skill's answer lines, and the
check of a run's answer against them."""

import json
import re
from pathlib import Path

from logs import read_log

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def number(name):
    return int(name[1:])


def recover(records):
    """(losers, redo's first LSN or None, the LSNs of the updates undone in order, {page: value after recovery})."""
    by_lsn = {}
    last = {}
    for rec in records:
        if by_lsn and rec.lsn <= max(by_lsn):
            raise ValueError(f"LSN {rec.lsn} is out of order")
        by_lsn[rec.lsn] = rec
        if rec.xid:
            if rec.prev != last.get(rec.xid):
                raise ValueError(f"LSN {rec.lsn}: prevLSN {rec.prev}, but {rec.xid}'s previous record is {last.get(rec.xid)}")
            last[rec.xid] = rec.lsn
    # Analysis, from the most recent complete checkpoint.
    ends = [rec for rec in records if rec.kind == "end_checkpoint"]
    if ends:
        begin = [rec for rec in records if rec.kind == "begin_checkpoint" and rec.lsn < ends[-1].lsn][-1]
        xacts = {xid: list(entry) for xid, entry in ends[-1].xacts.items()}
        dirty = dict(ends[-1].dirty)
        start = begin.lsn
    else:
        xacts, dirty, start = {}, {}, records[0].lsn
    for rec in records:
        if rec.lsn < start:
            continue
        if rec.xid:
            entry = xacts.setdefault(rec.xid, ["running", rec.lsn])
            entry[1] = rec.lsn
            if rec.kind == "commit":
                entry[0] = "committed"
            elif rec.kind == "abort":
                entry[0] = "aborting"
            elif rec.kind == "end":
                del xacts[rec.xid]
        if rec.kind in ("update", "clr") and rec.page not in dirty:
            dirty[rec.page] = rec.lsn
    losers = sorted((xid for xid, (status, _) in xacts.items() if status != "committed"), key=number)
    redo = min(dirty.values()) if dirty else None
    # Redo repeats history; undo rolls the losers back in one backward pass.
    values = {}
    for rec in records:
        if rec.kind in ("update", "clr"):
            values[rec.page] = rec.after
    following = {xid: xacts[xid][1] for xid in losers}
    undone = []
    while following:
        xid = max(following, key=following.get)
        rec = by_lsn[following[xid]]
        if rec.xid != xid:
            raise ValueError(f"LSN {rec.lsn} is not a record of {xid}")
        if rec.kind == "update":
            undone.append(rec.lsn)
            values[rec.page] = rec.before
            nxt = rec.prev
        elif rec.kind == "clr":
            nxt = rec.undo_next
        else:
            nxt = rec.prev
        if nxt is None:
            del following[xid]
        else:
            following[xid] = nxt
    return losers, redo, undone, dict(sorted(values.items(), key=lambda item: number(item[0])))


def expected(case, file, form):
    """The answer's lines for the case's log ``file`` in ``form``."""
    losers, redo, undone, values = recover(read_log(CASES / case / file, form))
    return [
        f"Losers: {', '.join(losers) or 'none'}",
        f"Redo starts at: {'none' if redo is None else redo}",
        f"Undo: {', '.join(map(str, undone)) or 'none'}",
        f"Final: {', '.join(f'{page} {value}' for page, value in values.items())}",
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every line matches"}
