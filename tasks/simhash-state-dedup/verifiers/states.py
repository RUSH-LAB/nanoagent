"""What every simhash-state-dedup verifier shares: the case's snapshot files, the student's SimHash and grouping
(src/plugin/pages.py: simhash, hamming and groups, copied below), and the reply's one line per page state checked."""

import hashlib
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
THRESHOLD = 6


def simhash(lines):
    sums = [0] * 64
    for line in lines:
        for token in line.split():
            value = int.from_bytes(hashlib.sha256(token.encode()).digest()[:8], "big")
            for bit in range(64):
                sums[bit] += 1 if value >> bit & 1 else -1
    return sum(1 << bit for bit in range(64) if sums[bit] > 0)


def hamming(left, right):
    return (left ^ right).bit_count()


def groups(prints):
    """Connected components of 'distance at most THRESHOLD', each sorted, sorted by first id."""
    ids, parent = sorted(prints), {}
    for snapshot_id in ids:
        parent[snapshot_id] = snapshot_id

    def root(snapshot_id):
        while parent[snapshot_id] != snapshot_id:
            snapshot_id = parent[snapshot_id]
        return snapshot_id

    for index, left in enumerate(ids):
        for right in ids[index + 1:]:
            if hamming(prints[left], prints[right]) <= THRESHOLD:
                parent[root(right)] = root(left)
    found = {}
    for snapshot_id in ids:
        found.setdefault(root(snapshot_id), []).append(snapshot_id)
    return sorted(found.values())


def answer(case):
    """One line per page state: the snapshot ids of the case's snapshots/ folder (file name without .txt)."""
    prints = {path.stem: simhash(path.read_text(encoding="utf-8").splitlines())
              for path in sorted((FILES / case / "snapshots").glob("*.txt"))}
    return [", ".join(group) for group in groups(prints)]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got == expected:
        return {"correct": True, "reason": f"the {len(expected)} page states are right"}
    return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
