"""Writes kw118-cache-trace's five cases (homework-style cache traces, one a simulator's trace file of hex addresses),
the verifiers, and checks that every plausible misreading of the cache rules changes some case:
python3 gen.py <repo>"""

import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/kw118-cache-trace"
sys.path.insert(0, str(TASK / "verifiers"))
import cachesim  # noqa: E402

TRACE = [0x1000, 0x1004, 0x1040, 0x2000, 0x1008, 0x3040, 0x2010, 0x1044, 0x4000, 0x1000, 0x3048, 0x2004]

# Each case: addresses (or the trace file's), sets, ways, block size, policy, prompt.
CASES = {
    "001": ([0, 4, 8, 0, 12, 16, 0, 8, 20], 1, 3, 4, "lru",
            "Can you check my answer for this cache problem? A fully associative cache with 3 lines, 4-byte blocks and "
            "LRU replacement, starting empty. The byte addresses accessed are 0, 4, 8, 0, 12, 16, 0, 8, 20. Which "
            "accesses hit, what gets evicted, and what's in the cache at the end?"),
    "002": ([0, 4, 8, 0, 12, 16, 0, 8, 20], 1, 3, 4, "fifo",
            "Quick check on a FIFO cache question: fully associative, 3 lines, 4-byte blocks, empty at the "
            "start, and the addresses are 0, 4, 8, 0, 12, 16, 0, 8, 20. Trace it for me please."),
    "003": ([0, 32, 64, 16, 96, 0, 128, 32, 80, 64], 4, 1, 16, "lru",
            "direct mapped cache, 4 sets, 16 byte blocks. accesses (byte addresses): 0, 32, 64, 16, 96, 0, 128, 32, "
            "80, 64. hit or miss for each one, and the final contents?"),
    "004": ([3, 18, 35, 7, 50, 66, 19, 34, 82, 2, 51, 98], 2, 2, 16, "lru",
            "I'm studying for my architecture midterm. Two-way set associative cache with 2 sets and 16-byte blocks, "
            "LRU, initially empty. The CPU reads byte addresses 3, 18, 35, 7, 50, 66, 19, 34, 82, 2, 51 and 98. Can "
            "you work out every hit and miss, the evictions and what the cache holds at the end?"),
    "005": (None, 4, 2, 64, "fifo",
            "My simulator dumped an address trace, it's attached. I want to trace it by hand through a 2-way "
            "set associative cache with 4 sets and 64-byte blocks using FIFO replacement, starting cold. Which "
            "accesses hit, what's evicted, and what's left in each set?"),
}

VERIFIER = '''"""Use case {n} of kw118-cache-trace."""

from cachesim import check_trace, replay{import_file}

# The cache the person describes: sets, ways per set, block size in bytes, replacement policy.
SETS, WAYS, BLOCK_SIZE, POLICY = {sets}, {ways}, {block}, "{policy}"
ADDRESSES = {addresses}
EXPECTED = replay(ADDRESSES, SETS, WAYS, BLOCK_SIZE, POLICY)


def check(run):
    return check_trace(run, EXPECTED)
'''

for n, (addresses, sets, ways, block, policy, prompt) in CASES.items():
    files = {}
    if addresses is None:
        folder = TASK / "use-cases/files" / n
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "trace.txt").write_text("".join(f"0x{a:08x}\n" for a in TRACE), encoding="utf-8")
        files = {"trace.txt": f"use-cases/files/{n}/trace.txt"}
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, sets=sets, ways=ways, block=block, policy=policy,
        import_file=", trace_file" if addresses is None else "",
        addresses=f'trace_file("{n}", "trace.txt")' if addresses is None else repr(addresses)), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": files}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")


def misread(addresses, sets, ways, block, policy, *, lru_on_hit=None, block_of=None, set_of=None, evict_address=False,
            fill_way0=False):
    """The cache rules written again, with one reading changed at a time."""
    lines = [[-1] * ways for _ in range(sets)]
    ages = [[-1] * ways for _ in range(sets)]
    out, hits = [], 0
    for time, address in enumerate(addresses):
        b = block_of(address, block) if block_of else address // block
        s = set_of(address, b, sets) if set_of else b % sets
        if b in lines[s]:
            i = lines[s].index(b)
            hits += 1
            out.append("hit")
            if (policy == "lru") if lru_on_hit is None else lru_on_hit:
                ages[s][i] = time
            continue
        if -1 in lines[s] and not fill_way0:
            i = lines[s].index(-1)
        elif fill_way0 and -1 in lines[s]:
            i = max(j for j in range(ways) if lines[s][j] == -1)
        else:
            i = min(range(ways), key=lambda j: ages[s][j])
        old = lines[s][i]
        out.append("miss" if old == -1 else f"miss, evicts block {old * block if evict_address else old}")
        lines[s][i], ages[s][i] = b, time
    out += [f"Hits: {hits}", f"Misses: {len(addresses) - hits}"]
    out += [f"Set {k}: " + ", ".join("empty" if x == -1 else str(x) for x in ws) for k, ws in enumerate(lines)]
    return out


MISTAKES = {
    "FIFO refreshed on a hit, like LRU": {"lru_on_hit": True},
    "LRU not refreshed on a hit": {"lru_on_hit": False},
    "the address used as the block": {"block_of": lambda a, b: a},
    "the set from the address, not the block": {"set_of": lambda a, b, s: a % s},
    "the evicted block given as its address": {"evict_address": True},
    "a block put in the last empty way": {"fill_way0": True},
}
bad = False
for n, (addresses, sets, ways, block, policy, _) in CASES.items():
    addresses = addresses if addresses is not None else TRACE
    expected = cachesim.replay(addresses, sets, ways, block, policy)
    assert expected == misread(addresses, sets, ways, block, policy), n
    print(n, expected)
for mistake, kw in MISTAKES.items():
    changed = []
    for n, (addresses, sets, ways, block, policy, _) in CASES.items():
        addresses = addresses if addresses is not None else TRACE
        if misread(addresses, sets, ways, block, policy, **kw) != misread(addresses, sets, ways, block, policy):
            changed.append(n)
    print(f"{mistake:42} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
