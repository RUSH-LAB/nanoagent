"""Writes kw118-page-translate's files, use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import random
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from translate import FILES, answer, entry, request, table_file, trace_file  # noqa: E402

E = entry
R = request

# 001: homework in the prompt
ONE = (8, 4, 2, [E(0, True, 1, True), E(1, True, 0, False), E(2, False, 0, True), E(3, True, 1, False)],
       [R(a, x) for a, x in [(0, "R"), (7, "W"), (8, "R"), (9, "W"), (15, "R"), (16, "R"), (23, "W"), (24, "R"),
                              (30, "W"), (31, "R"), (32, "R")]])
# 003: lab in the prompt, 1 KB pages
THREE = (1024, 8, 4, [E(0, True, 2, True), E(1, False, 0, False), E(2, True, 2, False), E(3, True, 0, True),
                      E(4, False, 0, True), E(5, True, 3, False), E(6, True, 1, True), E(7, False, 0, False)],
         [R(a, x) for a, x in [(1500, "W"), (2100, "R"), (2100, "W"), (100, "W"), (5000, "R"), (3071, "W"),
                                (7200, "W"), (5120, "W"), (8191, "R"), (8192, "R"), (6143, "R")]])
# 005: only pages 0 to 3 have entries
FIVE = (16, 8, 4, [E(0, True, 3, False), E(1, True, 0, True), E(2, False, 0, True), E(3, True, 2, True)],
        [R(a, x) for a, x in [(5, "R"), (5, "W"), (20, "W"), (33, "R"), (63, "W"), (64, "R"), (100, "W"), (127, "R"),
                               (128, "R"), (48, "W")]])


def write_table(case, entries):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    with (FILES / case / "page_table.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["page", "valid", "frame", "writable"])
        writer.writerows([e.page, int(e.resident), e.frame, int(e.writable)] for e in entries)


def write_trace(case, name, requests, hex_width=None):
    text = "".join(f"{'W' if r.access.value == 'write' else 'R'} {f'0x{r.address:0{hex_width}X}' if hex_width else r.address}\n"
                   for r in requests)
    (FILES / case / name).write_text(text)


rng = random.Random(118)
# 002: a 4 KiB-page table and a hex trace
two_entries = [E(p, rng.random() < 0.7, rng.randrange(8), rng.random() < 0.6) for p in range(16)]
two_entries = [e if e.resident else E(e.page, False, 0, e.writable) for e in two_entries]
write_table("002", two_entries)
two_requests = [R(rng.randrange(16 * 4096), rng.choice("RRW")) for _ in range(18)] + [R(0x10000, "R"), R(0xFFFF, "W")]
write_trace("002", "trace.txt", two_requests, 5)
# 004: a 256-byte-page table from the simulator and a decimal trace
four_entries = [E(p, rng.random() < 0.6, rng.randrange(16), rng.random() < 0.5) for p in range(64)]
four_entries = [e if e.resident else E(e.page, False, 0, e.writable) for e in four_entries]
write_table("004", four_entries)
four_requests = [R(rng.randrange(64 * 256 + 40), rng.choice("RW")) for _ in range(40)]
write_trace("004", "accesses.trace", four_requests)
assert table_file("002", "page_table.csv") == two_entries and trace_file("002", "trace.txt") == two_requests

CASES = {
    "001": (ONE, "prompt",
            "I keep getting this OS homework problem wrong, can you work it out so I can compare? Page size is 8 bytes, there are 4 virtual pages and"
            " 2 physical frames. Page table: page 0 is valid, frame 1, writable. Page 1 is valid, frame 0, read only."
            " Page 2 is not valid. Page 3 is valid, frame 1, read only. Translate these accesses in order: read 0,"
            " write 7, read 8, write 9, read 15, read 16, write 23, read 24, write 30, read 31, read 32."),
    "002": ((4096, 16, 8, "page_table.csv", "trace.txt"), "files",
            "Our VM simulator dumped its page table and the access trace, both attached. Pages are 4"
            " KiB, 16 virtual pages, 8 frames. What does each access in the trace translate to?"),
    "003": (THREE, "prompt",
            "Lab 6 question 2. 1 KB pages, 8 virtual pages, 4 frames. Page table: 0 present in frame 2, read/write. 1"
            " not present, read only. 2 present in frame 2, read only. 3 present in frame 0, read/write. 4 not present,"
            " read/write. 5 present in frame 3, read only. 6 present in frame 1, read/write. 7 not present, read only."
            " Accesses: W 1500, R 2100, W 2100, W 100, R 5000, W 3071, W 7200, W 5120, R 8191, R 8192, R 6143."
            " Which ones fault and what kind, and what are the physical addresses for the rest?"),
    "004": ((256, 64, 16, "page_table.csv", "accesses.trace"), "files",
            "Running a trace through my paging model: page_table.csv is the table and accesses.trace has the accesses"
            " (decimal addresses). 256 byte pages, 64 virtual pages, 16 frames. I want the result for each access to"
            " compare with my implementation."),
    "005": (FIVE, "prompt",
            "Quick paging question. 16 byte pages, 8 virtual pages, 4 frames. Only pages 0 to 3 have page table entries"
            " so far: page 0 is in frame 3 and read only, page 1 is in frame 0 and writable, page 2 is swapped out"
            " (writable), page 3 is in frame 2 and writable. What happens on read 5, write 5, write 20, read 33, write"
            " 63, read 64, write 100, read 127, read 128, write 48?"),
}

inputs = {}
for case, (given, kind, prompt) in CASES.items():
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if kind == "files":
        size, pages, frames, table, trace = given
        use["files"] = {n: f"use-cases/files/{case}/{n}" for n in (table, trace)}
        inputs[case] = (size, pages, frames, table_file(case, table), trace_file(case, trace))
        body = (f"# The page size, virtual pages and frames the prompt states, and its files.\n"
                f'EXPECTED = answer({size}, {pages}, {frames}, table_file("{case}", "{table}"), trace_file("{case}", "{trace}"))\n')
        names = "answer, check_answer, table_file, trace_file"
    else:
        size, pages, frames, entries, requests = given
        inputs[case] = given
        body = ("# The page table and accesses, as the prompt gives them.\nENTRIES = [\n"
                + "".join(f"    entry({e.page}, {e.resident}, {e.frame}, {e.writable}),\n" for e in entries) + "]\n"
                "REQUESTS = [" + ", ".join(f"request({r.address}, \"{'W' if r.access.value == 'write' else 'R'}\")" for r in requests) + "]\n"
                f"EXPECTED = answer({size}, {pages}, {frames}, ENTRIES, REQUESTS)\n")
        names = "answer, check_answer, entry, request"
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of kw118-page-translate: each access\'s translation or fault."""\n\n'
        f"from translate import {names}\n\n{body}\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(*inputs[case]))


# Check: every plausible mistake changes some case's answer.
def wrong(size, pages, frames, entries, requests, rule):
    table = {e.page: e for e in entries}
    out = []
    for n, r in enumerate(requests, 1):
        page, offset = divmod(r.address, size)
        e = table.get(page)
        write = r.access.value == "write"
        out.append(f"{n}. " + rule(r.address, page, offset, e, write, size, pages, frames))
    return out


def base(address, page, offset, e, write, size, pages, frames, *, protection_first=False, limit=None, read_only_reads=False,
         frame_of=None):
    if not 0 <= address < (limit if limit is not None else size * pages):
        return "address fault"
    if protection_first and e is not None and write and not e.writable:
        return "protection fault"
    if e is None or not e.resident:
        return "page fault"
    if (write or read_only_reads) and not e.writable:
        return "protection fault"
    return f"ok {(frame_of(e, page) if frame_of else e.frame) * size + offset}"


MISTAKES = {
    "protection checked before residency": dict(protection_first=True),
    "range taken as frames x page size": "frames",
    "reads of a read-only page fault": dict(read_only_reads=True),
    "page number used as the frame": dict(frame_of=lambda e, page: page),
    "last address counted as in range": "plus one",
}
for label, how in MISTAKES.items():
    found = []
    for case, args in inputs.items():
        size, pages, frames = args[:3]
        kw = how if isinstance(how, dict) else {"limit": frames * size if how == "frames" else size * pages + 1}
        if wrong(*args, lambda *a, kw=kw: base(*a, **kw)) != answer(*args):
            found.append(case)
    assert found, label
    print(f"{label}: changes cases {found}")
