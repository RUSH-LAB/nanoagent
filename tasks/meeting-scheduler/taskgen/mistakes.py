"""Checks that no meeting-scheduler case is degenerate: each plausible mistake gives a schedule the verifier rejects
(it breaks a rule, or holds fewer meetings than can be held) in at least one case. Run from the task's verifiers/."""

import copy
import sys

sys.path.insert(0, ".")
import rules  # noqa: E402
import schedule  # noqa: E402
from solve import options, solve  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
GIVEN = {case: (m.ROOMS, m.MEETINGS) for case in CASES for m in [__import__(f"verifier_{case}")]}


def judged(case, placements):
    week, _ = schedule.read_week(case, *GIVEN[case])
    most, _, _ = solve(week)
    return not rules.violations(week, placements) and len(placements) == most


def relaxed(change):
    """A schedule made by the exact search on a week changed by a misreading."""
    def make(case):
        week, _ = schedule.read_week(case, *GIVEN[case])
        wrong = copy.deepcopy(week)
        change(wrong)
        for meeting in wrong["meetings"]:
            meeting["open"] = rules.starts(meeting, wrong["busy"])
            meeting["rooms"] = rules.fitting(meeting, {room["room"]: room["capacity"] for room in wrong["rooms"]})
        return solve(wrong)[1]
    return make


def greedy(case):
    """First come, first served: each meeting in the file's order takes its first option that still fits."""
    week, _ = schedule.read_week(case, *GIVEN[case])
    taken, chosen = 0, []
    for found in options(week):
        for placement, cells in found:
            if not cells & taken:
                chosen.append(placement)
                taken |= cells
                break
    return chosen


def no_busy(week):
    week["busy"] = {person: {} for person in week["busy"]}


def no_capacity(week):
    for meeting in week["meetings"]:
        meeting["min_capacity"] = 0


def no_fixed_day(week):
    for meeting in week["meetings"]:
        meeting["day"] = None


def busy_to_inclusive(week):
    for days in week["busy"].values():
        for day, hours in days.items():
            days[day] = sorted(set(hours) | {hour + 1 for hour in hours if hour + 1 < rules.END_HOUR})


def touching_overlaps(week):
    """Back-to-back meetings read as overlapping: each meeting needs a free hour after it."""
    for meeting in week["meetings"]:
        meeting["hours"] += 1


def mistake(name, make):
    rejected = [case for case in CASES if not judged(case, make(case))]
    print(f"{name}: rejected in {rejected or 'NOTHING'}")
    return bool(rejected)


def shared_rooms(case):
    """Rooms ignored: each meeting placed as if it had a room to itself."""
    week, _ = schedule.read_week(case, *GIVEN[case])
    wrong = copy.deepcopy(week)
    wrong["rooms"] = [{"room": f"{room['room']}-{meeting['meeting']}", "capacity": room["capacity"]}
                      for meeting in wrong["meetings"] for room in week["rooms"]]
    for meeting in wrong["meetings"]:
        meeting["rooms"] = [f"{room}-{meeting['meeting']}" for room in meeting["rooms"]]
    return [{**placement, "room": placement["room"].rsplit("-", 1)[0]} for placement in solve(wrong)[1]]


assert all(judged(case, solve(schedule.read_week(case, *GIVEN[case])[0])[1]) for case in CASES)
results = [
    mistake("first come, first served", greedy),
    mistake("calendars ignored", relaxed(no_busy)),
    mistake("room sizes ignored", relaxed(no_capacity)),
    mistake("fixed days ignored", relaxed(no_fixed_day)),
    mistake("a busy block's end hour read as busy", relaxed(busy_to_inclusive)),
    mistake("back-to-back meetings read as overlapping", relaxed(touching_overlaps)),
    mistake("two meetings allowed in one room at once", shared_rooms),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
