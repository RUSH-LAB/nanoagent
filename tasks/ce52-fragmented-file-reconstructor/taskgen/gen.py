"""Writes each case's download parts (bytes_<start>-<end>.part, the bytes a range request returned) and its use case,
then checks that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import random
import shutil
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from checks import expected  # noqa: E402
from reassemble import FILES, PART, answer  # noqa: E402

rng = random.Random(52)


def sensor_csv(rows, seed):
    r = random.Random(seed)
    lines = ["timestamp,station,temp_c,humidity_pct,pressure_hpa"]
    for n in range(rows):
        lines.append(f"2026-11-{14 + n // 24:02d}T{n % 24:02d}:00:00Z,WX-{r.choice(['07', '12'])},{r.uniform(-3, 9):.1f},{r.randint(55, 98)},{r.uniform(995, 1030):.1f}")
    return ("\n".join(lines) + "\n").encode()


def notes_md():
    paras = [
        "# Field notes, week 46",
        "Monday: walked the north transect. Two new burrows near marker 14, both active. Soil still wet from Saturday.",
        "Tuesday: camera trap 3 had a dead battery again. Swapped it and moved the trap a metre east, away from the fence.",
        "Wednesday: counted 31 starlings on the wire by the barn at dusk, the most this autumn. No sign of the kestrel.",
        "Thursday: rain all day. Entered last week's data and backed up the SD cards.",
        "Friday: south transect. Fox scat at marker 6 and fresh digging under the hedge. Need a second camera there.",
        "To do: order batteries, ask Sam about the spare trap, check whether the burrows at 14 are rabbit or badger.",
    ]
    return ("\n\n".join(paras) + "\n").encode()


def access_log(lines, seed):
    r = random.Random(seed)
    paths = ["/", "/login", "/api/items", "/api/items/42", "/static/app.js", "/health"]
    out = []
    for n in range(lines):
        out.append(f'10.0.{r.randint(0, 3)}.{r.randint(2, 250)} - - [02/Dec/2026:03:{n // 6:02d}:{n * 7 % 60:02d} +0000] "GET {r.choice(paths)} HTTP/1.1" {r.choice([200, 200, 200, 304, 404, 500])} {r.randint(80, 5000)}')
    return ("\n".join(out) + "\n").encode()


def changed(data, start, end, seed, until):
    """The bytes of data[start:end] as a newer version of the file has them: some digits before offset until differ."""
    r = random.Random(seed)
    piece = bytearray(data[start:end])
    digits = [i for i, b in enumerate(piece) if chr(b).isdigit() and start + i < until]
    for i in r.sample(digits, 4):
        piece[i] = ord(str((int(chr(piece[i])) + r.randint(1, 9)) % 10))
    return bytes(piece)


# Each case: (file name, its bytes, folder, [(start, end asked, bytes returned or None for the original's)]).
sensor = sensor_csv(52, 1)
notes = notes_md()
readings = sensor_csv(60, 3)
results = sensor_csv(36, 4)
log = access_log(30, 5)
S, N, R, Q, L = len(sensor), len(notes), len(readings), len(results), len(log)
CASES = {
    "001": ("sensor_export.csv", sensor, "parts", [
        (0, 511, None), (512, 1023, sensor[512:812]), (800, 1311, None), (1312, 1823, b""), (1300, 1811, None),
        (1812, S - 1, None)]),
    "002": ("notes_export.md", notes, "pieces", [
        (0, 149, None), (150, 299, None), (300, 449, notes[300:370]), (450, 599, None)]),
    "003": ("readings.csv", readings, "downloads", [
        (0, 999, None), (1000, 1999, None), (1800, 2299, changed(readings, 1800, 2300, 9, 2000)), (2400, R - 1, None)]),
    "004": ("results.csv", results, "chunks", [
        (0, 799, None), (600, 1399, changed(results, 600, 1400, 11, 1400)), (700, 1199, None), (1200, Q - 1, None)]),
    "005": ("access.log", log, "parts", [
        *[(s, min(s + 255, L - 1), None) for s in range(0, L, 256)], (500, 755, None), (1100, 1355, b"")]),
}
assert all(end < len(data) for _, data, _, parts in CASES.values() for _, end, _ in parts)
PROMPTS = {
    "001": "My download of the weather station's sensor export kept dropping, so my script saved every range it got back"
    " as a separate file in the parts folder, named after the byte range it asked for. The server says the whole file"
    " is {:,} bytes. Can you stitch it back together as sensor_export.csv?",
    "002": "Same flaky connection as last week. notes_export.md came down in pieces, they're all in the pieces folder,"
    " and the full file should be {:,} bytes. Can you rebuild it, or tell me what's still missing?",
    "003": "I resumed a download of readings.csv over a couple of days and I'm no longer sure the pieces in downloads all"
    " come from the same version of the file. It's supposed to be {:,} bytes. Can you put it together as readings.csv"
    " and tell me if anything's off?",
    "004": "chunks has the parts of results.csv, which is {:,} bytes. reassemble it pls",
    "005": "From our ops channel: \"the log pull from the edge box only works in small ranges, so here are all the pieces,"
    " the full access.log is {:,} bytes\". Could you rebuild access.log from the parts folder?",
}
for case, (name, data, folder, parts) in CASES.items():
    out = FILES / case / folder
    shutil.rmtree(FILES / case, ignore_errors=True)
    out.mkdir(parents=True)
    for start, end, returned in parts:
        (out / f"bytes_{start}-{end}.part").write_bytes(data[start:end + 1] if returned is None else returned)
    files = {f"{folder}/{p.name}": f"use-cases/files/{case}/{folder}/{p.name}" for p in sorted(out.iterdir())}
    entry = {"prompt": PROMPTS[case].format(len(data)), "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (task / f"use-cases/{case}.json").write_text(json.dumps(entry, indent=2) + "\n")
    result = answer(case, folder, len(data), name)
    lines = result["answer"] if isinstance(result, dict) else result
    if isinstance(result, dict):
        assert result["files"][name].encode() == data
    print(case, name, len(data), lines)


# No case is degenerate: each plausible mistake changes some case's answer.
def report(case, transform):
    name, data, folder, _ = CASES[case]
    fragments = []
    for path in sorted((FILES / case / folder).iterdir()):
        start, end = (int(g) for g in PART.fullmatch(path.name).groups())
        fragments.append(transform(start, end, path.read_bytes()))
    found = expected({"size": len(data), "fragments": [f for f in fragments if f]})
    return found["status"], found["missing"], found["conflicts"]


def plain(start, end, body):
    return {"id": "x", "offset": start, "data_hex": body.hex()}


def trust_names(start, end, body):
    # Coverage taken from the name: bytes the part lacks are taken as present (any value, here 0x20).
    return {"id": "x", "offset": start, "data_hex": (body + b" " * (end + 1 - start - len(body))).hex()}


def last_wins(case):
    name, data, folder, _ = CASES[case]
    cells = [None] * len(data)
    for path in sorted((FILES / case / folder).iterdir(), key=lambda p: int(PART.fullmatch(p.name).group(1))):
        start = int(PART.fullmatch(path.name).group(1))
        for i, b in enumerate(path.read_bytes()):
            cells[start + i] = b
    missing = any(c is None for c in cells)
    return ("incomplete" if missing else "complete", None, None)


right = {case: report(case, plain) for case in CASES}
flipped = [case for case in CASES if report(case, trust_names) != right[case]]
assert flipped
print("part names trusted for coverage: changes cases", flipped)
flipped = [case for case in CASES if right[case][0] == "conflict" and last_wins(case)[0] != "conflict"]
assert flipped
print("overlaps resolved by last-wins: changes cases", flipped)
flipped = [case for case in CASES if right[case][0] == "conflict" and right[case][1]]
assert flipped
print("missing put before conflict in the status: changes cases", flipped)
flipped = [case for case in CASES if right[case][0] != "conflict" and any(
    int(PART.fullmatch(a.name).group(1)) < int(PART.fullmatch(b.name).group(1)) <= int(PART.fullmatch(a.name).group(2))
    for a in (FILES / case / CASES[case][2]).iterdir() for b in (FILES / case / CASES[case][2]).iterdir() if a != b)]
assert flipped
print("agreeing overlaps called conflicts: changes cases", flipped)
