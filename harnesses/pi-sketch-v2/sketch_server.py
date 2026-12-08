"""Version 2 of pi-sketch's server (harnesses/pi-sketch): the same sketches, with the summary cut to MAX_TEXT = 1,500
characters, since version 1's summary of up to 6,000 characters stayed in the context and raised every later call's
input; and a text file over BIG characters that is not a table (a saved web page) is given only its size and first
lines, since no sketch of it helped.

An MCP server with one tool, profile_files: a bounded summary of every file in the working directory, made in one
streaming pass per file with three sketches from the course, so an agent can see what it was given in one call instead
of listing and printing files one at a time. Standard library only.

- Reservoir sampling (algorithm R) keeps a uniform sample of K_SAMPLE rows or lines, whatever the file's length.
- K minimum values (KMV) estimates each column's number of distinct values from the K_DISTINCT smallest hashes.
- A Count-Min sketch (DEPTH x WIDTH counters) estimates how often each value occurs; the values it estimates highest
  are kept as heavy-hitter candidates and reported with their estimated counts.

A text file of at most WHOLE characters is shown whole instead, since a sketch of it would be no shorter. Each sketch
keeps a fixed amount of memory, so a file's summary is the same size however large it is. Counts are
estimates (KMV can be off either way, Count-Min only over-counts), and the summary says so: it is for orientation, and
answers are still computed with code over the whole file.

MCP over stdio is JSON-RPC 2.0, one message per line: it answers initialize, tools/list, tools/call and ping, and ignores
notifications (messages with no id).
"""

import csv
import hashlib
import heapq
import io
import json
import os
import random
import sqlite3
import sys
from pathlib import Path

K_SAMPLE = 2  # rows or lines in each reservoir sample
K_DISTINCT = 64  # hashes KMV keeps per column
DEPTH, WIDTH = 4, 512  # Count-Min sketch rows and counters per row
TOP = 2  # heavy hitters reported per column
CANDIDATES = 32  # heavy-hitter candidates kept while streaming
MAX_FILES = 20
MAX_CELL = 60  # characters of a value shown
MAX_LINE = 120  # characters of a sampled line shown
MAX_TEXT = 1500  # characters of the whole summary
WHOLE = 1200  # a text file this short is shown whole: a sketch of it would be no shorter and would leave lines out
SQLITE_ROWS = 100_000  # rows streamed per table at most
BIG = 50_000  # a text file longer than this that is not a table gets only its size and first lines

TOOL = {
    "name": "profile_files",
    "description": (
        "Summarize every file in the working directory in one call: for each file its type and size; for a CSV its "
        "row count, columns, a random sample of rows and, per column, an estimated number of distinct values and its "
        "most frequent values; for a SQLite database the same per table; for any other text its line count, first "
        "lines, a random sample of lines and the most frequent line prefixes; a text file of at most 1,200 characters is "
        "shown whole. Counts are sketch estimates for orientation only: compute answers with code over the full files."
    ),
    "inputSchema": {"type": "object", "properties": {}},
}


def h64(text: str, salt: int = 0) -> int:
    return int.from_bytes(hashlib.blake2b(text.encode("utf-8", "surrogatepass"), digest_size=8, salt=salt.to_bytes(16, "little")).digest(), "little")


class Reservoir:
    """Algorithm R: after n items, each is in the sample with probability K_SAMPLE / n."""

    def __init__(self, seed: str):
        self.items: list[tuple[int, object]] = []
        self.seen = 0
        self.random = random.Random(h64(seed))

    def add(self, item) -> None:
        self.seen += 1
        if len(self.items) < K_SAMPLE:
            self.items.append((self.seen, item))
        elif (slot := self.random.randrange(self.seen)) < K_SAMPLE:
            self.items[slot] = (self.seen, item)

    def sample(self) -> list:
        return [item for _, item in sorted(self.items, key=lambda pair: pair[0])]


class KMV:
    """The K_DISTINCT smallest of the values' hashes, as fractions of 2**64; distinct ~ (k - 1) / k-th smallest."""

    def __init__(self):
        self.heap: list[int] = []  # negated, so the largest kept hash is on top
        self.kept: set[int] = set()

    def add(self, value: str) -> None:
        x = h64(value)
        if x in self.kept:
            return
        if len(self.heap) < K_DISTINCT:
            heapq.heappush(self.heap, -x)
            self.kept.add(x)
        elif x < -self.heap[0]:
            self.kept.discard(-heapq.heappushpop(self.heap, -x))
            self.kept.add(x)

    def estimate(self) -> str:
        if len(self.heap) < K_DISTINCT:
            return str(len(self.heap))  # fewer distinct values than K: the count is exact
        return f"~{round((K_DISTINCT - 1) / (-self.heap[0] / 2**64))}"


class CountMin:
    """Count-Min sketch with heavy-hitter candidates: an estimate is the smallest of a value's DEPTH counters."""

    def __init__(self):
        self.rows = [[0] * WIDTH for _ in range(DEPTH)]
        self.candidates: dict[str, int] = {}

    def add(self, value: str) -> None:
        cells = [h64(value, salt=row + 1) % WIDTH for row in range(DEPTH)]
        for row, cell in enumerate(cells):
            self.rows[row][cell] += 1
        estimate = min(self.rows[row][cell] for row, cell in enumerate(cells))
        if value in self.candidates or len(self.candidates) < CANDIDATES:
            self.candidates[value] = estimate
        else:
            lowest = min(self.candidates, key=self.candidates.get)
            if estimate > self.candidates[lowest]:
                del self.candidates[lowest]
                self.candidates[value] = estimate

    def top(self) -> list[tuple[str, int]]:
        return sorted(self.candidates.items(), key=lambda item: (-item[1], item[0]))[:TOP]


def cut(value, limit: int = MAX_CELL) -> str:
    text = "NULL" if value is None else str(value).replace("\n", "\\n")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def columns_summary(names: list[str], sketches: list[tuple[KMV, CountMin]]) -> list[str]:
    """One line per column with a repeated value; the columns whose values the sketch saw no repeat of share a line."""
    lines, unique = [], []
    for name, (kmv, cms) in zip(names, sketches):
        top = ", ".join(f"{cut(value, 30)!r} x{count}" for value, count in cms.top() if count > 1)
        if top:
            lines.append(f"    {cut(name.split()[0], 40)}: {kmv.estimate()} distinct; most frequent {top}")
        else:
            unique.append(cut(name.split()[0], 40))
    if unique:
        lines.insert(0, f"    no repeated value: {', '.join(unique)}")
    return lines


def profile_rows(rows, header: list[str], seed: str) -> tuple[int, list[str]]:
    """Stream rows through a reservoir and per-column KMV and Count-Min sketches."""
    reservoir, sketches, count = Reservoir(seed), [(KMV(), CountMin()) for _ in header], 0
    for row in rows:
        count += 1
        reservoir.add(row)
        for (kmv, cms), value in zip(sketches, row):
            text = "NULL" if value is None else str(value)
            kmv.add(text)
            cms.add(text)
    lines = columns_summary(header, sketches)
    lines.append("    sample rows: " + " | ".join("(" + ", ".join(cut(v, 30) for v in row) + ")" for row in reservoir.sample()))
    return count, lines


def profile_csv(name: str, text: str) -> list[str]:
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    reader = csv.reader(io.StringIO(text), dialect)
    header = next(reader, [])
    count, lines = profile_rows(reader, header, name)
    return [f"  CSV, {count} data rows, columns: {', '.join(cut(name, 40) for name in header)}", *lines]


def profile_sqlite(path: Path, name: str) -> list[str]:
    lines = []
    connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
        lines.append(f"  SQLite database, tables: {', '.join(tables)}")
        for table in tables:
            info = connection.execute(f'PRAGMA table_info("{table}")').fetchall()
            header = [f"{column[1]} {column[2]}".strip() for column in info]
            cursor = connection.execute(f'SELECT * FROM "{table}" LIMIT {SQLITE_ROWS}')
            count, body = profile_rows(cursor, header, f"{name}:{table}")
            lines += [f"  table {table}: {count} rows, columns: {', '.join(header)}", *body]
    finally:
        connection.close()
    return lines


def profile_text(name: str, text: str) -> list[str]:
    """Lines: count, the first few, a reservoir sample, and the most frequent prefixes (a line up to its first space
    or colon, digits replaced by 0), which show a log's or a vCard's structure."""
    reservoir, prefixes, count, first = Reservoir(name), CountMin(), 0, []
    for line in text.splitlines():
        count += 1
        if len(first) < 2:
            first.append(line)
        reservoir.add(line)
        head = line.strip().split(" ", 1)[0].split(":", 1)[0]
        prefixes.add("".join("0" if ch.isdigit() else ch for ch in head)[:40])
    common = ", ".join(f"{prefix!r} x{n}" for prefix, n in prefixes.top() if n > 1)
    return [
        f"  text, {count} lines" + (f"; most frequent line prefixes: {common}" if common else ""),
        *(f"    first: {cut(line, MAX_LINE)}" for line in first),
        *(f"    sample: {cut(line, MAX_LINE)}" for line in reservoir.sample() if line not in first),
    ]


def profile(path: Path, name: str) -> list[str]:
    title = f"{name} ({path.stat().st_size:,} bytes)"
    with path.open("rb") as handle:
        magic = handle.read(16)
    if magic.startswith(b"SQLite format 3"):
        return [title, *profile_sqlite(path, name)]
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return [title, "  binary file"]
    if len(text) <= WHOLE:
        return [title, "  whole file (small enough to show in full):", *(f"    {line}" for line in text.splitlines())]
    if path.suffix.lower() in {".csv", ".tsv"}:
        return [title, *profile_csv(name, text)]
    if len(text) > BIG:
        return [title, f"  text, {text.count(chr(10)) + 1} lines, too long to sketch usefully; first lines:",
                *(f"    {cut(line, MAX_LINE)}" for line in text.splitlines()[:2])]
    return [title, *profile_text(name, text)]


def summary(root: Path) -> str:
    files = sorted(p.relative_to(root) for p in root.rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts))
    if not files:
        return "The working directory holds no files."
    out = [f"{len(files)} file(s) in the working directory. Counts marked ~ and frequencies are sketch estimates."]
    for relative in files[:MAX_FILES]:
        try:
            out += profile(root / relative, relative.as_posix())
        except (OSError, ValueError, sqlite3.Error, csv.Error) as error:
            out.append(f"{relative.as_posix()}: could not be read ({error})")
    if len(files) > MAX_FILES:
        out.append(f"... and {len(files) - MAX_FILES} more file(s)")
    text = "\n".join(out)
    if len(text) <= MAX_TEXT:
        return text
    return text[: text.rfind("\n", 0, MAX_TEXT - 40)] + "\n... (summary cut at its size limit)"


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "sketch", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "profile_files":
        try:
            text, failed = summary(Path(os.getcwd())), False
        except OSError as error:
            text, failed = f"error: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    try:
        reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
    except LookupError as error:
        reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
    print(json.dumps(reply), flush=True)
