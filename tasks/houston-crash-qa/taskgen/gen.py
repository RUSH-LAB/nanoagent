"""Makes each case's crash export with the student's generator (src/datagen/make_crashes.py), searching seeds until
the case's plausible mistakes all change its answer, and writes its use case and verifier.

python3 gen.py <task folder>
"""

import csv
import json
import random
import statistics
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import crashes  # noqa: E402
from ask import FILES, answer  # noqa: E402

ROADS = ["I-45", "I-10", "US-59", "I-610", "BW-8"]
WEATHER = (["clear"] * 70) + (["rain"] * 22) + (["fog"] * 8)
SEVERITY = (["none"] * 45) + (["minor"] * 35) + (["serious"] * 15) + (["fatal"] * 5)
HOURS = [h for h in range(24) for _ in range(5 if h in (7, 8, 16, 17, 18) else 2 if 6 <= h <= 21 else 1)]
INJURIES = {"none": (0, 0), "minor": (1, 2), "serious": (1, 4), "fatal": (1, 6)}
COLUMNS = ["crash_id", "date", "weekday", "hour", "road", "severity", "vehicles", "injuries", "weather", "lighting"]


def make(seed, start, days, count, prefix):
    """The student's make_crashes.main, with its seed, dates and size as arguments."""
    rng = random.Random(seed)
    rows = []
    for number in range(1, count + 1):
        day = start + timedelta(days=rng.randrange(days))
        hour = rng.choice(HOURS)
        severity = rng.choice(SEVERITY)
        rows.append({
            "crash_id": f"{prefix}-{number:04d}", "date": day.isoformat(), "weekday": day.strftime("%A"),
            "hour": hour, "road": rng.choice(ROADS), "severity": severity,
            "vehicles": rng.choice([1, 1, 2, 2, 2, 3, 3, 4, 5]), "injuries": rng.randint(*INJURIES[severity]),
            "weather": rng.choice(WEATHER), "lighting": "day" if 6 <= hour < 18 else "night",
        })
    return rows


def top(counter):
    best = max(counter.values())
    return sorted(str(key) for key, n in counter.items() if n == best)


def rate_top(rows, hurt):
    totals = Counter(r["weather"] for r in rows)
    shares = {w: sum(1 for r in rows if r["weather"] == w and hurt(r)) / totals[w] for w in totals}
    best = max(shares.values())
    return sorted(w for w, s in shares.items() if s == best)


def weekend(rows, days=("Saturday", "Sunday")):
    return top(Counter(r["hour"] for r in rows if r["weekday"] in days))


def bw8(rows):
    return [r["hour"] for r in rows if r["road"] == "BW-8"]


# Each case: question, then the plausible mistakes as functions of the rows, each giving the wrong answer.
MISTAKES = {
    "WORST_ROAD": {
        "serious only, fatal left out": lambda rows: top(Counter(r["road"] for r in rows if r["severity"] == "serious")),
        "every crash counted": lambda rows: top(Counter(r["road"] for r in rows)),
    },
    "RISKIEST_WEATHER": {
        "injury crashes counted, not their share": lambda rows: top(Counter(r["weather"] for r in rows if r["injuries"] >= 1)),
        "serious or fatal share instead of any injury": lambda rows: rate_top(rows, lambda r: r["severity"] in ("serious", "fatal")),
    },
    "WEEKEND_HOUR": {
        "one hour of a tie": lambda rows: weekend(rows)[:1],
        "Saturday only": lambda rows: weekend(rows, ("Saturday",)),
        "Friday counted as weekend": lambda rows: weekend(rows, ("Friday", "Saturday", "Sunday")),
        "every day": lambda rows: weekend(rows, tuple({r["weekday"] for r in rows})),
    },
    "BW8_MEDIAN_HOUR": {
        "mean instead of median": lambda rows: [round(statistics.fmean(bw8(rows)), 2)],
        "lower middle value": lambda rows: [statistics.median_low(bw8(rows))],
        "every road": lambda rows: [statistics.median(r["hour"] for r in rows)],
    },
    "BIG_CRASH_INJURIES": {
        "more than 3 vehicles": lambda rows: [sum(r["injuries"] for r in rows if r["vehicles"] > 3)],
        "crashes counted, not people": lambda rows: [sum(1 for r in rows if r["vehicles"] >= 3)],
        "injury crashes counted": lambda rows: [sum(1 for r in rows if r["vehicles"] >= 3 and r["injuries"] >= 1)],
    },
}
CASES = {
    "001": ("freeway_crashes_2025H1.csv", "WORST_ROAD", date(2025, 1, 1), 181, 400, "HOU",
            "I've attached our freeway crash export for the first half of 2025. Which road"
            " had the most serious crashes?"),
    "002": ("crashes_jul_sep_2025.csv", "RISKIEST_WEATHER", date(2025, 7, 1), 92, 260, "HOU",
            "Quick one for a safety briefing: looking at the attached crash data for July to September 2025, in which weather is a crash most"
            " likely to injure someone?"),
    "003": ("crash_records.csv", "WEEKEND_HOUR", date(2024, 9, 1), 122, 300, "HC",
            "From the attached crash records, what hour of the day sees the most crashes on weekends? We're deciding when to"
            " put the extra patrol units out on Saturdays and Sundays."),
    "004": ("bw8_study_export.csv", "BW8_MEDIAN_HOUR", date(2025, 3, 1), 61, 220, "HOU",
            "For my report on the Beltway I need the median hour of day of the BW-8 crashes in the attached study export."
            " The file has the other freeways in it too."),
    "005": ("crashes_2024.csv", "BIG_CRASH_INJURIES", date(2024, 1, 1), 366, 500, "HOU",
            "How many people in total were injured in crashes involving three or more vehicles? The data is in"
            " crashes_2024.csv."),
}
for case, (name, question, start, days, count, prefix, prompt) in CASES.items():
    for seed in range(1, 100000):
        rows = make(seed * 7 + int(case), start, days, count, prefix)
        crashes.ROWS[:] = rows
        key = crashes._answer(crashes.Question[question])
        right = key.accepted or [round(key.number, 2)]
        extra = question != "WEEKEND_HOUR" or len(right) > 1
        extra = extra and (question != "BW8_MEDIAN_HOUR" or len(bw8(rows)) % 2 == 0 and right[0] % 1)
        if extra and all(sorted(map(str, wrong(rows))) != sorted(map(str, right)) for wrong in MISTAKES[question].values()):
            break
    else:
        raise SystemExit(f"no seed for case {case}")
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}},
        indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of houston-crash-qa: {crashes.Question[question].value}"""\n\n'
        "from ask import answer, check_answer\n\n"
        "# The question the prompt asks, in the student's words.\n"
        f'EXPECTED = answer("{case}", "{name}", "{question}")\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, question, answer(case, name, question), "| mistakes give:",
          {label: wrong(rows) for label, wrong in MISTAKES[question].items()})
