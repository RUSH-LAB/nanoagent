"""An MCP server with one tool, sketch: a compact, randomized summary of the input files in the working folder, so
that the model learns their format, fields and rare values from one call instead of paging through them.

For every file (or the one named) it reports its size and kind and, for record files (CSV, a JSON list, JSON lines,
XML with a repeated element, iCalendar events), the record count, each field with its value types, how many records
leave it empty, an estimate of its distinct values (HyperLogLog, 2^10 registers, about 3% error), its smallest and
largest value, and its rarest values that the summary would otherwise hide (flags and categories seen in under 5% of
records). Then a uniform random sample of records (reservoir sampling, Algorithm R) instead of the first lines, so
records far from the head of a long file are as likely to be shown. The sample's seed is fixed, so a file always gives
the same summary. Standard library only; MCP over stdio as JSON-RPC 2.0, one message per line.
"""

import csv
import hashlib
import io
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SAMPLE = 6
MAX_FIELDS = 40
TOOL = {
    "name": "sketch",
    "description": (
        "Summarise the input files in the working folder in one call: each file's kind, size and, for record files "
        "(CSV, JSON lists or lines, XML such as GPX, iCalendar), the record count, every field with its types, empty "
        "count, distinct-value estimate, min and max, its rare values, and a uniform random sample of whole records. "
        "Call it once before reading any file, instead of cat/head/grep. Optional: path, one file or folder."
    ),
    "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}},
}


class HyperLogLog:
    """Flajolet et al.'s distinct-count sketch with 2^10 registers and the small-range correction."""

    def __init__(self, bits: int = 10):
        self.bits, self.registers = bits, [0] * (1 << bits)

    def add(self, value: str) -> None:
        hashed = int.from_bytes(hashlib.blake2b(value.encode(), digest_size=8).digest(), "big")
        index, rest = hashed >> (64 - self.bits), hashed & ((1 << (64 - self.bits)) - 1)
        rank = (64 - self.bits) - rest.bit_length() + 1
        self.registers[index] = max(self.registers[index], rank)

    def count(self) -> int:
        m = len(self.registers)
        estimate = 0.7213 / (1 + 1.079 / m) * m * m / sum(2.0**-r for r in self.registers)
        zeros = self.registers.count(0)
        if estimate <= 2.5 * m and zeros:
            estimate = m * math.log(m / zeros)
        return round(estimate)


class Field:
    def __init__(self):
        self.types, self.empty, self.hll, self.low, self.high = {}, 0, HyperLogLog(), None, None
        self.small: dict[str, int] = {}  # exact counts while few distinct values

    def add(self, value) -> None:
        kind = "null" if value is None else type(value).__name__
        self.types[kind] = self.types.get(kind, 0) + 1
        if value is None or value == "":
            self.empty += 1
            return
        text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        self.hll.add(text)
        key = value if isinstance(value, (int, float)) and not isinstance(value, bool) else text
        if self.low is None or _less(key, self.low):
            self.low = key
        if self.high is None or _less(self.high, key):
            self.high = key
        if self.small is not None:
            self.small[text] = self.small.get(text, 0) + 1
            if len(self.small) > 30:
                self.small = None


def _less(a, b) -> bool:
    try:
        return a < b
    except TypeError:
        return str(a) < str(b)


def records(path: Path):
    """(kind, iterator of dict records) for a record file, else (kind, None)."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    suffix = path.suffix.lower()
    if suffix in (".csv", ".tsv", ".txt") and "\n" in text:
        try:
            dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        if suffix != ".txt" or dialect.delimiter in ",;\t|":
            return f"CSV (delimiter {dialect.delimiter!r})", csv.DictReader(io.StringIO(text), dialect=dialect)
    if suffix in (".json", ".jsonl", ".ndjson"):
        try:
            data = json.loads(text)
            if isinstance(data, list):
                return "JSON list", (item if isinstance(item, dict) else {"value": item} for item in data)
            if isinstance(data, dict):
                lists = [k for k, v in data.items() if isinstance(v, list) and v and isinstance(v[0], dict)]
                if lists:
                    return f"JSON object, records under {lists[0]!r} (keys: {', '.join(list(data)[:12])})", iter(data[lists[0]])
                return "JSON object", iter([data])
        except json.JSONDecodeError:
            return "JSON lines", (json.loads(line) for line in text.splitlines() if line.strip())
    if suffix == ".ics" or text.startswith("BEGIN:VCALENDAR"):
        return "iCalendar (records are VEVENTs)", _events(text)
    if suffix in (".gpx", ".xml", ".kml", ".tcx") or text.lstrip().startswith("<?xml"):
        return _xml(text)
    return "text", None


def _events(text: str):
    unfolded = re.sub(r"\r?\n[ \t]", "", text)
    event = None
    for line in unfolded.splitlines():
        if line == "BEGIN:VEVENT":
            event = {}
        elif line == "END:VEVENT" and event is not None:
            yield event
            event = None
        elif event is not None and ":" in line:
            key, value = line.split(":", 1)
            event[key] = value


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _xml(text: str):
    root = ET.fromstring(text)
    counts: dict[str, int] = {}
    rich: set[str] = set()  # elements with attributes or child elements: the candidates for a record
    for element in root.iter():
        counts[local(element.tag)] = counts.get(local(element.tag), 0) + 1
        if element.attrib or len(element):
            rich.add(local(element.tag))
    repeated = [tag for tag, n in counts.items() if n > 1 and tag in rich and tag != local(root.tag)]
    tag = max(repeated, key=lambda t: counts[t]) if repeated else local(root.tag)
    parents = {child: parent for parent in root.iter() for child in parent}

    def flat(element):
        record = {f"@{k}": v for k, v in element.attrib.items()}
        for child in element.iter():
            if child is not element and len(child) == 0 and (child.text or "").strip():
                record[local(child.tag)] = child.text.strip()
        groups = [local(p.tag) for p in _ancestors(element, parents)]
        record["(path)"] = "/".join(reversed(groups))
        return record

    structure = ", ".join(f"{t} x{n}" for t, n in sorted(counts.items(), key=lambda kv: -kv[1])[:15])
    return f"XML, records are <{tag}> (element counts: {structure})", (flat(e) for e in root.iter() if local(e.tag) == tag)


def _ancestors(element, parents):
    while element in parents:
        element = parents[element]
        yield element


def summary(path: Path, root: Path) -> str:
    size = path.stat().st_size
    head = f"## {path.relative_to(root)} ({size:,} bytes)"
    try:
        kind, rows = records(path)
    except Exception as error:  # a file the sketch cannot parse is shown as text
        kind, rows = f"unparsed ({type(error).__name__}: {error})", None
    if rows is None:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        shown = "\n".join(lines[:25])
        return f"{head}\n{kind}, {len(lines)} lines; the first {min(25, len(lines))}:\n{shown}"
    fields: dict[str, Field] = {}
    order: list[str] = []
    sample, rng, n = [], random.Random(580), 0
    for row in rows:
        n += 1
        for key, value in row.items():
            if key not in fields:
                fields[key] = Field()
                order.append(key)
            fields[key].add(value)
        if len(sample) < SAMPLE:
            sample.append(row)
        else:
            slot = rng.randrange(n)
            if slot < SAMPLE:
                sample[slot] = row
    out = [head, f"{kind}: {n:,} records, {len(order)} fields"]
    for key in order[:MAX_FIELDS]:
        f = fields[key]
        types = "/".join(f"{t}" for t in f.types)
        line = f"- {key}: {types}; empty {f.empty}; ~{min(f.hll.count(), n - f.empty)} distinct"
        if f.low is not None:
            line += f"; min {str(f.low)[:40]!r}, max {str(f.high)[:40]!r}"
        if f.small:
            common = sorted(f.small.items(), key=lambda kv: -kv[1])
            line += "; values " + ", ".join(f"{v[:30]!r} x{c}" for v, c in common[:8])
            rare = [v for v, c in common[8:] if c < 0.05 * n]
            if rare:
                line += "; rare " + ", ".join(repr(v[:30]) for v in rare[:6])
        out.append(line)
    if len(order) > MAX_FIELDS:
        out.append(f"- ... and {len(order) - MAX_FIELDS} more fields")
    out.append(f"random sample of {len(sample)} records:")
    out += [json.dumps(row, ensure_ascii=False)[:500] for row in sample]
    return "\n".join(out)


def sketch(argument: str | None) -> str:
    root = Path.cwd()
    target = (root / argument) if argument else root
    if target.is_file():
        files = [target]
    else:
        files = sorted(p for p in target.rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts))
    if not files:
        return "no files"
    return "\n\n".join(summary(p, root) for p in files[:12]) + ("" if len(files) <= 12 else f"\n\n... {len(files) - 12} more files")


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "sketch", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "sketch":
        try:
            text, failed = sketch((params.get("arguments") or {}).get("path")), False
        except Exception as error:
            text, failed = f"error: {type(error).__name__}: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


if __name__ == "__main__":
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
        except LookupError as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
        print(json.dumps(reply), flush=True)
