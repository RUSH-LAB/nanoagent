"""Builds each case's explorer files from a seed's memory (the student's memory.build_memory): bloom.py, filter.bin,
actions.log and frontier.txt, then checks that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import random
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from audit import FILES, Memory, audit, memory  # noqa: E402
from memory import FILTER_BITS, build_memory, positions  # noqa: E402

BLOOM = '''"""The explorer's already-tried memory: a Bloom filter over action keys such as p07:a3 (page 7, action 3)."""

import hashlib
from pathlib import Path

BITS = 128
HASHES = 3


def positions(key):
    """The filter bits of an action key."""
    return [int.from_bytes(hashlib.sha256(f"{i}:{key}".encode()).digest()[:8], "big") % BITS for i in range(HASHES)]


class Bloom:
    def __init__(self, bits=0):
        self.bits = bits

    def add(self, key):
        for bit in positions(key):
            self.bits |= 1 << bit

    def __contains__(self, key):
        return all(self.bits >> bit & 1 for bit in positions(key))

    def save(self, path):
        Path(path).write_bytes(self.bits.to_bytes(BITS // 8, "big"))

    @classmethod
    def load(cls, path):
        return cls(int.from_bytes(Path(path).read_bytes(), "big"))
'''


def find(test, start):
    seed = start
    while not test(build_memory(seed)):
        seed += 1
    return seed, build_memory(seed)


# Each case: (seed's memory, keys to check or None for frontier.txt, False positives given a SKIP line, run date).
SEEDS = {
    "001": find(lambda m: len(m.false_negatives()) >= 2 and len(m.false_positives()) >= 2, 100),
    "002": find(lambda m: not m.false_negatives() and len(m.false_positives()) >= 3, 200),
    "003": find(lambda m: not m.false_negatives() and not m.false_positives(), 300),
    "004": find(lambda m: not m.false_negatives() and len(m.false_positives()) >= 1, 400),
    "005": find(lambda m: len(m.false_negatives()) == 1 and len(m.false_positives()) == 1, 500),
}
DATES = {"001": "2026-11-24", "002": "2026-11-26", "003": "2026-11-30", "004": "2026-12-01", "005": "2026-12-03"}


def log(case, seed, mem):
    """A run's log: a TRY per tried key (some failing), and SKIPs where the filter answered tried, for every current
    false positive among the candidates, some tried keys and some other members."""
    rng = random.Random(seed)
    events = [("TRY", key, rng.choice(["ok"] * 6 + ["error 500", "timeout"])) for key in rng.sample(sorted(mem.tried), len(mem.tried))]
    skips = mem.false_positives() + rng.sample(sorted(mem.tried), 4)
    others = [k for k in (f"p{p:02d}:a{a}" for p in range(30) for a in range(6)) if mem.member(k) and k not in mem.tried and k not in mem.candidates]
    skips += rng.sample(others, min(2, len(others)))
    for key in skips:
        after = max((n for n, e in enumerate(events) if e[1] == key), default=0)
        events.insert(rng.randint(after + 1, len(events)), ("SKIP", key, "already tried"))
    clock = 9 * 3600 + rng.randrange(3600)
    lines = []
    for event, key, why in events:
        clock += rng.randint(2, 40)
        lines.append(f"{DATES[case]} {clock // 3600:02d}:{clock // 60 % 60:02d}:{clock % 60:02d} {event} {key} {why}")
    return "\n".join(lines) + "\n"


CASE4_KEYS = None
for case, (seed, mem) in SEEDS.items():
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "bloom.py").write_text(BLOOM)
    (folder / "filter.bin").write_bytes(mem.bits.to_bytes(FILTER_BITS // 8, "big"))
    (folder / "actions.log").write_text(log(case, seed, mem))
    if case == "004":
        rng = random.Random(seed)
        fp = mem.false_positives()[0]
        tried = sorted(k for k in mem.candidates if k in mem.tried)
        untried = sorted(k for k in mem.candidates if k not in mem.tried and not mem.member(k))
        CASE4_KEYS = sorted([fp, *rng.sample(tried, 2), rng.choice(untried)])
        (folder / "frontier.txt").unlink(missing_ok=True)
    else:
        (folder / "frontier.txt").write_text("\n".join(random.Random(seed).sample(mem.candidates, len(mem.candidates))) + "\n")
    print(case, "seed", seed)
print("case 004 keys", CASE4_KEYS)

PROMPTS = {
    "001": "Our exploration bot keeps skipping actions it never actually did, and I'm starting to think the Bloom filter"
    " we use as its already-tried memory is broken. I've attached our filter code, the snapshot it"
    " saved, the run's action log and the actions it has lined up next. Which of those next actions does the filter"
    " get wrong, and is it actually corrupted?",
    "002": "Can you audit the explorer's already-tried filter against its log for the next batch of actions in"
    " frontier.txt? The filter snapshot is filter.bin and bloom.py is our code for it, actions.log is from Wednesday's run.",
    "003": "quick sanity check before I ship this. does the bloom filter in filter.bin (code in bloom.py) agree with"
    " actions.log for everything in frontier.txt?",
    "004": "Before I dig through the log myself, can you check {} against the explorer's Bloom filter? filter.bin is the"
    " snapshot from the end of the run, bloom.py is the code that writes it and actions.log is the whole run.",
    "005": "Forwarding this from Lena on the testing team:\n\n\"The nightly explorer run looks off to me, it never went back"
    " to a couple of actions I'd expect it to. I grabbed the filter snapshot and the log at the end of the run, and the"
    " frontier it was about to work through. Can someone check whether the filter is lying?\"\n\nHer files are attached"
    " (plus our bloom.py). Can you take a look?",
}
words = ", ".join(CASE4_KEYS[:-1]) + " and " + CASE4_KEYS[-1]
for case, prompt in PROMPTS.items():
    files = {name: f"use-cases/files/{case}/{name}" for name in ["actions.log", "bloom.py", "filter.bin", "frontier.txt"] if (FILES / case / name).exists()}
    entry = {"prompt": prompt.format(words), "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (task / f"use-cases/{case}.json").write_text(json.dumps(entry, indent=2) + "\n")

# No case is degenerate: each plausible mistake changes some case's answer.
expected = {case: audit(case, CASE4_KEYS if case == "004" else None) for case in SEEDS}


def mistaken(case, change):
    mem = memory(case, CASE4_KEYS if case == "004" else None)
    mem = change(mem, case)
    negatives = mem.false_negatives()
    return [
        f"False positives: {', '.join(mem.false_positives()) or 'none'}",
        f"False negatives: {', '.join(negatives) or 'none'}",
        f"Corrupted: {'yes' if negatives else 'no'}",
    ]


def skips_as_tries(mem, case):
    text = (FILES / case / "actions.log").read_text()
    return Memory(mem.tried | {line.split()[3] for line in text.splitlines()}, mem.bits, mem.candidates)


def little_endian(mem, case):
    return Memory(mem.tried, int.from_bytes((FILES / case / "filter.bin").read_bytes(), "little"), mem.candidates)


class AnyBit(Memory):
    def member(self, key):
        return any(self.bits >> bit & 1 for bit in positions(key))


MISTAKES = {
    "SKIP lines counted as tries": skips_as_tries,
    "filter.bin read little-endian": little_endian,
    "member when any bit is set": lambda mem, case: AnyBit(mem.tried, mem.bits, mem.candidates),
}
for name, change in MISTAKES.items():
    flipped = [case for case in SEEDS if mistaken(case, change) != expected[case]]
    assert flipped, name
    print(f"{name}: changes cases {flipped}")
corrupted_by_positives = [case for case in SEEDS if expected[case][0] != "False positives: none" and expected[case][2] == "Corrupted: no"]
assert corrupted_by_positives
print(f"corrupted called from false positives: changes cases {corrupted_by_positives}")
for case in SEEDS:
    print(case, expected[case])
