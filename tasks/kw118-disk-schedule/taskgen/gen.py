"""Write kw118-disk-schedule's verifiers and use cases; check that every plausible mistake changes some case.
Run from the worktree: <repo>/.venv/bin/python gen.py"""

import json
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/kw118-disk-schedule"
sys.path.insert(0, str(TASK / "verifiers"))
import disk  # noqa: E402

# (prompt, cylinders, head, requests, policies, direction)
CASES = {
    "001": ("Checking my OS homework. Disk with 200 cylinders (0 to 199), head at 53 and moving toward 0, queue is 98, 183, 37, 122, 14, 124, 65, 67. What's the SCAN schedule and the total head movement?",
            200, 53, [98, 183, 37, 122, 14, 124, 65, 67], ["scan"], "down"),
    "002": ("Quick one: SSTF on a 100-cylinder disk, head at cylinder 50, pending requests 45, 55, 30, 70 and 62 in that order. What order does it serve them and how far does the head travel in total?",
            100, 50, [45, 55, 30, 70, 62], ["sstf"], "up"),
    "003": ("Exam practice question: a disk drive has 5,000 cylinders, numbered 0 to 4999. The drive is currently serving a request at cylinder 2150, and the previous request was at cylinder 1805. The queue of pending requests, in FIFO order, is 2069, 1212, 2296, 2800, 544, 1618, 356, 1523, 4965, 3681. Starting from the current head position, what is the total distance (in cylinders) that the disk arm moves to satisfy all the pending requests for FCFS, SSTF and SCAN? Please give the paths too so I can compare with my working.",
            5000, 2150, [2069, 1212, 2296, 2800, 544, 1618, 356, 1523, 4965, 3681], ["fcfs", "sstf", "scan"], "up"),
    "004": ("Our toy disk simulator has 64 cylinders. Head at 12, sweeping upward, and the requests waiting are 40, 19, 33, 27 and 51. I want the SCAN path and total movement to check the simulator's output.",
            64, 12, [40, 19, 33, 27, 51], ["scan"], "up"),
    "005": ("Head is at 63 on a 100-cylinder disk, heading towards the higher cylinders. Requests arrive as 70, 12, 70, 45, 88, 12. Can you give me the FCFS and the SCAN schedules with total head movement for each?",
            100, 63, [70, 12, 70, 45, 88, 12], ["fcfs", "scan"], "up"),
}


def schedule(cylinders, head, requests, policy, direction, mistake=None):
    pending, path = list(range(len(requests))), [head]
    up = direction == "up" if mistake != "direction-flipped" else direction != "up"
    while pending:
        if policy == "fcfs":
            chosen = pending[0]
        elif policy == "sstf":
            tie = (lambda i: -requests[i]) if mistake == "sstf-tie-high" else (lambda i: requests[i])
            chosen = min(pending, key=lambda i: (abs(path[-1] - requests[i]), tie(i), i))
        else:
            ahead = [i for i in pending if (requests[i] >= path[-1]) == up or requests[i] == path[-1]]
            if not ahead:
                if mistake != "look":
                    path.append(cylinders - 1 if up else 0)
                if mistake == "c-scan":
                    path.append(0 if up else cylinders - 1)
                    chosen = None
                up = not up if mistake != "c-scan" else up
                continue
            chosen = min(ahead, key=lambda i: (abs(requests[i] - path[-1]), i))
        pending.remove(chosen)
        path.append(requests[chosen])
    if policy == "scan" and mistake == "always-to-end" and path[-1] != (cylinders - 1 if up else 0):
        path.append(cylinders - 1 if up else 0)
    movement = sum(abs(b - a) for a, b in zip(path, path[1:]))
    return [f"{policy.upper()} path: {', '.join(map(str, path))}", f"{policy.upper()} head movement: {movement}"]


MISTAKES = ["direction-flipped", "sstf-tie-high", "look", "c-scan", "always-to-end"]
VERIFIER = '''"""Use case {n} of kw118-disk-schedule: the schedules its prompt asks for."""

from disk import check_lines, lines

# What the prompt says: cylinders, head, requests in arrival order, policies asked for in order, the head's direction.
EXPECTED = lines({cylinders}, {head}, {requests!r}, {policies!r}, {direction!r})


def check(run):
    return check_lines(run, EXPECTED)
'''
caught = {mistake: [] for mistake in MISTAKES}
for n, (prompt, cylinders, head, requests, policies, direction) in CASES.items():
    want = disk.lines(cylinders, head, requests, policies, direction)
    mine = [line for policy in policies for line in schedule(cylinders, head, requests, policy, direction)]
    assert mine == want, (n, mine, want)
    print(n, " | ".join(want))
    for mistake in MISTAKES:
        if [line for policy in policies for line in schedule(cylinders, head, requests, policy, direction, mistake)] != want:
            caught[mistake].append(n)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, cylinders=cylinders, head=head, requests=requests, policies=policies, direction=direction), encoding="utf-8")
    (TASK / f"use-cases/{n}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py"}, indent=2) + "\n", encoding="utf-8")
for mistake, hits in caught.items():
    print(f"{mistake:18} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
