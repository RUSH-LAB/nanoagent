"""Writes ce52-byte-fragment-rebuilder's starting files (each case's interrupted ranged download: the downloader's
state file and its folder of range parts) and checks in code that every plausible mistake changes some case's
answer. Run from the worktree with python3."""

import hashlib
import importlib
import json
import shutil
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/ce52-byte-fragment-rebuilder"
sys.path.insert(0, str(TASK / "verifiers"))

import cases_v2  # noqa: E402
import download  # noqa: E402

def orders(rng, rows):
    lines = ["order_id,order_date,customer_id,sku,quantity,unit_price,currency,status"]
    for n in range(rows):
        lines.append(
            f"{100000 + n},2025-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d},C{rng.randint(1000, 9999)},"
            f"SKU-{rng.randint(100, 999)}-{rng.choice('ABCDEFGH')},{rng.randint(1, 12)},{rng.randint(199, 99999) / 100:.2f},EUR,"
            f"{rng.choice(['shipped', 'delivered', 'returned', 'cancelled', 'processing'])}"
        )
    return "\n".join(lines) + "\n"


def sensors(rng, rows):
    lines = ["timestamp,station,temperature_c,humidity_pct,pressure_hpa"]
    for n in range(rows):
        lines.append(
            f"2025-03-{1 + n // 288:02d}T{n % 288 * 5 // 60:02d}:{n % 288 * 5 % 60:02d}:00Z,ST-{rng.randint(1, 9):02d},"
            f"{rng.uniform(-5, 25):.2f},{rng.uniform(20, 99):.1f},{rng.uniform(980, 1040):.1f}"
        )
    return "\n".join(lines) + "\n"


def inventory(rng, rows):
    lines = ["sku,warehouse,on_hand,reserved,reorder_point,last_counted"]
    for n in range(rows):
        lines.append(
            f"SKU-{200 + n:04d},{rng.choice(['AMS', 'RTM', 'BRU', 'LYS'])},{rng.randint(0, 9999):04d},{rng.randint(0, 999):03d},"
            f"{rng.randint(10, 500):03d},2025-11-{rng.randint(1, 28):02d}"
        )
    return "\n".join(lines) + "\n"


def survey(rng, rows):
    lines = ["response_id,submitted_at,q1,q2,q3,q4,q5,nps"]
    for n in range(rows):
        lines.append(
            f"R{50000 + n},2025-10-{rng.randint(1, 31):02d} {rng.randint(0, 23):02d}:{rng.randint(0, 59):02d},"
            + ",".join(str(rng.randint(1, 5)) for _ in range(5))
            + f",{rng.randint(0, 10)}"
        )
    return "\n".join(lines) + "\n"


def access(rng, rows):
    lines = []
    for n in range(rows):
        lines.append(
            f"10.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)} - - [30/Nov/2025:{n * 17 // 3600 % 24:02d}:"
            f"{n * 17 // 60 % 60:02d}:{n * 17 % 60:02d} +0000] \"GET /api/v2/items/{rng.randint(1, 99999)} HTTP/1.1\" "
            f"{rng.choice([200, 200, 200, 304, 404, 500])} {rng.randint(120, 9000)}"
        )
    return "\n".join(lines) + "\n"


def changed(text, rng, count, region):
    """The same file after the server's copy changed: ``count`` digits inside ``region`` (start, end) replaced, length kept."""
    chars = list(text)
    spots = [i for i in range(*region) if chars[i].isdigit()]
    for i in sorted(rng.sample(spots, count)):
        chars[i] = str((int(chars[i]) + 1 + rng.randint(0, 7)) % 10)
    return "".join(chars)


def cases():
    return cases_v2.cases(orders, sensors, inventory, survey, access, changed)


def write():
    for case, (name, url, versions, parts) in cases().items():
        folder = TASK / "use-cases/files" / case
        if folder.exists():
            shutil.rmtree(folder)
        (folder / f"{name}.parts").mkdir(parents=True)
        size = len(versions["a"].encode())
        (folder / f"{name}.download.json").write_text(
            json.dumps(
                {"url": url, "content_length": size, "etag": f'"{hashlib.sha256(name.encode()).hexdigest()[:12]}"', "connections": 4,"parts_dir": f"{name}.parts", "state": "interrupted"},
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        for start, end, held, version, suffix in parts:
            data = versions[version].encode()[start : start + held]
            assert start + held <= size and end < size and held <= end - start + 1
            path = folder / f"{name}.parts" / f"{start:08d}-{end:08d}{suffix}.part"
            assert not path.exists()
            path.write_bytes(data)


# ---- mistakes ------------------------------------------------------------------------------------------------
def cells_by(task, rule):
    size = task["size"]
    covering = [[] for _ in range(size)]
    for fragment in task["fragments"]:
        data = bytes.fromhex(fragment["data_hex"])
        for i, value in enumerate(data):
            covering[fragment["offset"] + i].append(value)
    cells = []
    for values in covering:
        if not values:
            cells.append(-1)
        elif rule == "first":
            cells.append(values[0])
        elif rule == "last":
            cells.append(values[-1])
        elif rule == "majority":
            best = max(set(values), key=values.count)
            cells.append(best if values.count(best) > len(values) / 2 else -2)
        else:
            cells.append(values[0] if len(set(values)) == 1 else -2)
    return cells


def runs(cells, sentinel):
    out, start = [], None
    for i, value in enumerate(cells + [None]):
        if value == sentinel and start is None:
            start = i
        elif value != sentinel and start is not None:
            out.append({"start": start, "end": i})
            start = None
    return out


def lines_of(cells, missing=None, conflicts=None, status_order=("conflict", "incomplete")):
    missing = runs(cells, -1) if missing is None else missing
    conflicts = runs(cells, -2) if conflicts is None else conflicts
    status = "complete"
    for name in reversed(status_order):
        if (name == "conflict" and conflicts) or (name == "incomplete" and missing):
            status = name
    return [f"Status: {status}", f"Missing: {download.spans(missing)}", f"Conflicts: {download.spans(conflicts)}"]


def by_names(task):
    """Coverage from the parts' names (their requested end), bytes from what they hold."""
    cells = cells_by(task, "set")
    covered = set()
    for fragment in task["fragments"]:
        start, end = map(int, download.PART.fullmatch(fragment["id"]).groups())
        covered.update(range(start, end + 1))
    return lines_of(cells, missing=runs([0 if i in covered else -1 for i in range(task["size"])], -1))


def whole_overlap(task):
    cells = cells_by(task, "set")
    conflicts = runs(cells, -2)
    marked = [i for i, v in enumerate(cells) if v == -2]
    if marked:
        overlaps = [
            (max(a["offset"], b["offset"]), min(a["offset"] + len(a["data_hex"]) // 2, b["offset"] + len(b["data_hex"]) // 2))
            for a in task["fragments"]
            for b in task["fragments"]
            if a is not b
        ]
        hit = [(s, e) for s, e in overlaps if s < e and any(s <= i < e for i in marked)]
        conflicts = [{"start": min(s for s, _ in hit), "end": max(e for _, e in hit)}]
    return lines_of(cells, conflicts=conflicts)


def exclusive_end(task):
    found = download.expected(task)
    as_text = lambda ranges: ", ".join(f"{r['start']}-{r['end']}" for r in ranges) or "none"  # noqa: E731
    return [f"Status: {found['status']}", f"Missing: {as_text(found['missing'])}", f"Conflicts: {as_text(found['conflicts'])}"]


MISTAKES = {
    "coverage from the parts' names": by_names,
    "first part wins an overlap": lambda task: lines_of(cells_by(task, "first")),
    "last part wins an overlap": lambda task: lines_of(cells_by(task, "last")),
    "majority wins an overlap": lambda task: lines_of(cells_by(task, "majority")),
    "incomplete before conflict": lambda task: lines_of(cells_by(task, "set"), status_order=("incomplete", "conflict")),
    "the whole overlap as the conflict": whole_overlap,
    "ranges with an exclusive end": exclusive_end,
}


def report():
    built = cases()
    right = {}
    for case, (name, *_rest) in built.items():
        right[case] = download.solve(TASK / "use-cases/files" / case, name)[0]
        assert importlib.import_module(f"verifier_{case}").EXPECTED in (right[case], {"answer": right[case], "files": {name: download.solve(TASK / "use-cases/files" / case, name)[1]}})
        print(case, name, *right[case], sep="\n  ")
    failed = []
    for label, mistake in MISTAKES.items():
        changed_cases = [case for case, (name, *_rest) in built.items() if mistake(download.task(TASK / "use-cases/files" / case, name)) != right[case]]
        print(f"{label}: changes {changed_cases}")
        failed += [] if changed_cases else [label]
    assert not failed, failed


if __name__ == "__main__":
    write()
    report()
