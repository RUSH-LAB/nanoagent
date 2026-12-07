"""A week of watching told in words, planned with the student's simulation (rules.plan), and the check of an answer.

A case states its shows as (title, leaves or None, [(episode number, minutes), ...]) and its free time as
(start, end) pairs, each time a weekday and a 24-hour clock time ("Wednesday 23:00"), as the person tells them.
The week is Monday to Sunday; any real Monday serves, since the answer names weekdays.
"""

import json
import re
from pathlib import Path

from clock import day_text
from contract import Block, Episode, Outcome, Show, Watchlist, Week
from rules import plan

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DATES = {day: f"2026-03-{2 + index:02d}" for index, day in enumerate(DAYS)}  # 2026-03-02 is a Monday
WORDS = {Outcome.LEFT: "left", Outcome.OUT_OF_TIME: "out of time"}


def stamp(when: str) -> str:
    day, clock = when.split()
    return f"{DATES[day]} {clock}"


def weekday(minutes: int) -> str:
    return next(day for day, date in DATES.items() if date == day_text(minutes))


def expected(shows, blocks) -> list[str]:
    """The answer's lines: one per weekday with the episodes ending that day, then one per show in watchlist order."""
    watchlist = Watchlist(
        shows=[Show(title=title, leaves=None if leaves is None else stamp(leaves), episodes=[Episode(number=n, minutes=m) for n, m in episodes]) for title, leaves, episodes in shows]
    )
    week = Week(first_day=DATES["Monday"], last_day=DATES["Sunday"], blocks=[Block(start=stamp(start), end=stamp(end)) for start, end in blocks])
    made = plan(watchlist, week)
    lines = []
    for date, watches in made.days:
        day = next(name for name, value in DATES.items() if value == date)
        lines.append(f"{day}: {', '.join(f'{watch.show} {watch.episode}' for watch in watches) or 'none'}")
    for title, outcome, at, unwatched in made.shows:
        if outcome == Outcome.FINISHED:
            lines.append(f"{title}: finished {weekday(at)} {at // 60 % 24:02d}:{at % 60:02d}")
        else:
            lines.append(f"{title}: {WORDS[outcome]}, unwatched {', '.join(str(number) for number in unwatched)}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every day and every show is right"}

