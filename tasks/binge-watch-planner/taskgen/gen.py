"""Write binge-watch-planner's verifiers from the cases below and check that every plausible mistake changes some case.

Run: <repo>/.venv/bin/python gen.py <repo>
"""

import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/binge-watch-planner"
sys.path.insert(0, str(TASK / "verifiers"))
import week  # noqa: E402

CASES = {
    # Touching blocks on Tuesday, a show leaving Tuesday 21:00, a block over midnight.
    "001": (
        [
            ("Glass Harbour", "Tuesday 21:00", [(1, 45), (2, 60), (3, 50), (4, 40)]),
            ("The Ninth Kitchen", None, [(1, 30), (2, 30), (3, 60)]),
            ("Saltmarsh", None, [(1, 25), (2, 50)]),
        ],
        [
            ("Monday 19:00", "Monday 19:45"),
            ("Monday 20:00", "Monday 21:00"),
            ("Tuesday 20:00", "Tuesday 21:00"),
            ("Tuesday 21:00", "Tuesday 22:00"),
            ("Wednesday 23:00", "Thursday 00:40"),
            ("Friday 19:00", "Friday 20:00"),
            ("Saturday 10:00", "Saturday 11:00"),
        ],
    ),
    # Mid-season, one show; the last episode that fits ends exactly when it leaves.
    "002": (
        [("Copper Line", "Thursday 22:00", [(5, 50), (6, 50), (7, 50), (8, 55)])],
        [("Monday 20:00", "Monday 21:00"), ("Tuesday 20:30", "Tuesday 21:30"), ("Thursday 21:10", "Thursday 22:00"), ("Friday 20:00", "Friday 21:00")],
    ),
    # A show never reached leaves on Wednesday: it has left, while the one after it ran out of time.
    "003": (
        [
            ("Orbital", None, [(1, 58), (2, 58), (3, 58), (4, 58), (5, 58)]),
            ("Hollow Pines", "Wednesday 23:59", [(1, 40), (2, 40)]),
            ("Night Ferry", None, [(1, 30), (2, 30)]),
        ],
        [("Monday 21:00", "Monday 22:00"), ("Tuesday 21:00", "Tuesday 22:00"), ("Thursday 21:00", "Thursday 22:00"), ("Saturday 14:00", "Saturday 15:30")],
    ),
    # An episode that would end after its show leaves, in a block too short for it: the show is gone and the next
    # one starts in the same block. A late block whose first episode ends exactly at midnight.
    "004": (
        [
            ("Bright Fields", "Wednesday 22:00", [(3, 45), (4, 45), (5, 70)]),
            ("Deep Shelf", None, [(1, 25), (2, 25), (3, 25)]),
            ("Marrow", None, [(1, 60)]),
        ],
        [("Tuesday 20:00", "Tuesday 20:50"), ("Wednesday 21:00", "Wednesday 22:20"), ("Friday 23:35", "Saturday 01:00")],
    ),
    # Commute and home blocks that touch, a long finale that never fits, and plenty of free time in total.
    "005": (
        [
            ("Westward", None, [(7, 42), (8, 42), (9, 95)]),
            ("Small Hours", None, [(1, 22), (2, 22), (3, 22)]),
        ],
        [
            ("Monday 08:10", "Monday 08:55"),
            ("Monday 17:30", "Monday 18:15"),
            ("Monday 18:15", "Monday 19:15"),
            ("Wednesday 17:30", "Wednesday 18:15"),
            ("Wednesday 18:15", "Wednesday 19:15"),
            ("Saturday 09:00", "Saturday 10:00"),
            ("Saturday 10:00", "Saturday 11:00"),
        ],
    ),
}


def at(when):
    day, clock = when.split()
    return week.DAYS.index(day) * 1440 + int(clock[:2]) * 60 + int(clock[3:])


def simulate(shows, blocks, mistake=None):
    """The answer's lines for a case, with ``mistake`` (None follows the skill)."""
    spans = [[at(s), at(e)] for s, e in blocks]
    if mistake == "merge-touching":
        merged = []
        for span in spans:
            if merged and span[0] <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], span[1])
            else:
                merged.append(span)
        spans = merged
    queue = [[title, None if leaves is None else at(leaves), list(episodes)] for title, leaves, episodes in shows]
    watched, finished, left = [], {}, set()
    index = 0
    for start, end in spans:
        now = start
        while index < len(queue):
            title, leaves, episodes = queue[index]
            if not episodes:
                index += 1
                continue
            number, minutes = episodes[0]
            finish = now + minutes
            late = leaves is not None and (finish >= leaves if mistake == "leave-strict" else finish > leaves)
            if late and mistake != "block-first":
                left.add(title)
                index += 1
                continue
            if finish > end:
                if mistake == "skip-ahead":
                    later = [i for i in range(index + 1, len(queue)) if queue[i][2] and now + queue[i][2][0][1] <= end]
                    if later:
                        i = later[0]
                        n2, m2 = queue[i][2].pop(0)
                        watched.append((queue[i][0], n2, now + m2))
                        now += m2
                        if not queue[i][2]:
                            finished[queue[i][0]] = now
                        continue
                break
            if late:
                left.add(title)
                index += 1
                continue
            episodes.pop(0)
            watched.append((title, number, finish))
            now = finish
            if not episodes:
                finished[title] = finish
                index += 1
    closes = spans[-1][1] if spans else 0
    lines = []
    for d, day in enumerate(week.DAYS):
        def counts(end):
            when = end - 1 if mistake == "midnight-before" else end
            return when // 1440 == d
        names = [f"{t} {n}" for t, n, e in watched if counts(e)]
        if mistake == "day-started":
            minutes = {(t, n): m for t, _, eps in shows for n, m in eps}
            names = [f"{t} {n}" for t, n, e in watched if (e - minutes[(t, n)]) // 1440 == d]
        lines.append(f"{day}: {', '.join(names) or 'none'}")
    for title, leaves, episodes in shows:
        unwatched = [n for n, _ in episodes if not any(t == title and w == n for t, w, _ in watched)]
        if not unwatched:
            e = finished[title]
            lines.append(f"{title}: finished {week.DAYS[e // 1440]} {e // 60 % 24:02d}:{e % 60:02d}")
        else:
            gone = title in left or (mistake != "left-only-if-stopped" and leaves is not None and at(leaves) <= closes)
            lines.append(f"{title}: {'left' if gone else 'out of time'}, unwatched {', '.join(map(str, unwatched))}")
    return lines


MISTAKES = ["merge-touching", "leave-strict", "block-first", "skip-ahead", "midnight-before", "day-started", "left-only-if-stopped"]

for case, (shows, blocks) in CASES.items():
    want = week.expected(shows, blocks)
    assert simulate(shows, blocks) == want, (case, simulate(shows, blocks), want)
    print(case, " | ".join(want))
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of binge-watch-planner: the shows and free time its prompt tells, planned with the student's rules."""

from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = {shows!r}
# The free-time blocks, in order.
BLOCKS = {blocks!r}
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
''',
        encoding="utf-8",
    )
for mistake in MISTAKES:
    hits = [case for case, (shows, blocks) in CASES.items() if simulate(shows, blocks, mistake) != week.expected(shows, blocks)]
    print(f"{mistake:22} caught by {', '.join(hits) or 'NONE'}")
