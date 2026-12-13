"""What every memory-pressure-planner verifier shares: the open apps read from the case's files as the skill reads them
(listed_from_files: an app's memory is the sum of its processes' rows in the process export, its reopen time from the
notes), the student's rules (verifier/checks.py: used, protected and cheapest, copied below), and the reply checked: any
set of closable apps that frees enough for the least total reopen time is right."""

import csv
import itertools
import json
import re
from dataclasses import dataclass
from pathlib import Path

@dataclass
class App:
    name: str
    memory_mb: int
    app_class: str
    unsaved: bool
    reopen_s: int


def used(os_mb, apps):
    total = os_mb
    for app in apps:
        total += app.memory_mb
    return total


def protected(app):
    return app.app_class == "foreground" or app.unsaved


def cheapest(apps, need_mb):
    """The smallest total reopen_s of closable apps freeing at least need_mb, or None if none do.

    most[c] is the most memory a set of apps with total reopen_s exactly c frees (-1: no such set).
    """
    if need_mb <= 0:
        return 0
    closable = [app for app in apps if not protected(app)]
    budget = sum(app.reopen_s for app in closable)
    most = [-1] * (budget + 1)
    most[0] = 0
    for app in closable:
        for cost in range(budget, app.reopen_s - 1, -1):
            before = most[cost - app.reopen_s]
            if before >= 0 and before + app.memory_mb > most[cost]:
                most[cost] = before + app.memory_mb
    return next((cost for cost in range(budget + 1) if most[cost] >= need_mb), None)


def apps_of(listed):
    """listed: (name, MB, in use, unsaved work, seconds to reopen) per open app, as the prompt says."""
    return [App(name, mb, "foreground" if in_use else "background", unsaved, seconds)
            for name, mb, in_use, unsaved, seconds in listed]


FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def listed_from_files(case, export, in_use, unsaved, notes="reopen_times.txt"):
    """(name, MB, in use, unsaved work, seconds to reopen) per open app of use-cases/files/<case>/: its memory the sum of
    its processes' rows in ``export`` (columns Process, App, Memory (MB)), its reopen time from ``notes`` ("App: 12 s"
    per line; 0 for an app the notes leave out, which must be protected), and the app in use and those with unsaved work
    as the prompt says."""
    memory = {}
    with open(FILES / case / export, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            app = row["App"].strip()
            memory[app] = memory.get(app, 0) + int(row["Memory (MB)"])
    seconds = {}
    for line in (FILES / case / notes).read_text(encoding="utf-8").splitlines():
        if found := re.fullmatch(r"\s*(.+?):\s*(\d+)\s*s\s*", line):
            seconds[found.group(1)] = int(found.group(2))
    listed = [(name, mb, name == in_use, name in unsaved, seconds.get(name, 0)) for name, mb in memory.items()]
    if missing := [name for name, _, use, keep, _ in listed if not (use or keep) and name not in seconds]:
        raise ValueError(f"case {case}: no reopen time for {missing}")
    return listed


def lines(close, cost):
    return [f"Close: {', '.join(sorted(close)) or 'nothing'}", f"Reopen time: {cost} s"]


def solve(apps, os_mb, target_mb):
    """(need, best cost or None, one right answer's lines): the first cheapest set in a plain search."""
    need = used(os_mb, apps) - target_mb
    best = cheapest(apps, need)
    if best is None:
        return need, None, ["Close: not possible"]
    closable = [app for app in apps if not protected(app)]
    for size in range(len(closable) + 1):
        for chosen in itertools.combinations(closable, size):
            if sum(a.memory_mb for a in chosen) >= need and sum(a.reopen_s for a in chosen) == best:
                return need, best, lines([a.name for a in chosen], best)
    raise ValueError("no set at the cheapest cost")


def check_answer(run, listed, os_mb, target_mb):
    need, best, example = solve(apps_of(listed), os_mb, target_mb)
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if best is None or got == example:
        return ({"correct": True, "reason": f"the answer is {got}"} if got == example else
                {"correct": False, "reason": f"the answer is {got}, not {example}: even closing every closable app "
                                             f"frees less than the {need} MB needed"})
    match = re.fullmatch(r"Close: (.+)", got[0]) if len(got) == 2 else None
    if not match or match.group(1) == "not possible":
        return {"correct": False, "reason": f"the answer is {got}, not two lines like {example}"}
    names = [] if match.group(1) == "nothing" else match.group(1).split(", ")
    apps = {app.name: app for app in apps_of(listed)}
    if names != sorted(names) or len(set(names)) != len(names) or any(name not in apps for name in names):
        return {"correct": False, "reason": f"{got[0]!r} does not name distinct open apps in A-Z order"}
    if any(protected(apps[name]) for name in names):
        return {"correct": False, "reason": f"{got[0]!r} closes a protected app (foreground or unsaved work)"}
    freed, cost = sum(apps[n].memory_mb for n in names), sum(apps[n].reopen_s for n in names)
    if got != lines(names, cost):
        return {"correct": False, "reason": f"{got[1]!r}: those apps take {cost} s to reopen"}
    if freed < need:
        return {"correct": False, "reason": f"{got[0]!r} frees {freed} MB, but {need} MB must go"}
    if cost != best:
        return {"correct": False, "reason": f"{got[0]!r} costs {cost} s of reopening, but {best} s is enough"}
    return {"correct": True, "reason": f"{got[0]!r} frees {freed} MB of the {max(need, 0)} MB needed for {cost} s"}
