"""Writes pc-coverage-timeline's policy admin exports, use cases and verifiers, and checks that no case is
degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import random
import sys
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import coverage  # noqa: E402
import timeline  # noqa: E402
from timeline import FILES, answer  # noqa: E402

FIELDS = {"deductible": (250, 500, 750, 1000, 1500, 2500), "coinsurance_pct": (0, 10, 15, 20, 25, 30),
          "limit": (10000, 25000, 50000, 100000, 250000)}


def day(d):
    return d.isoformat()


def scenario(rng, policies, claims_per):
    versions, endorsements, claims = [], [], []
    for n in range(policies):
        policy = f"{rng.choice(['HP', 'AP'])}-{rng.randrange(10000, 99999)}"
        line = "health" if policy.startswith("HP") else "auto"
        start = date(2025, rng.randrange(1, 4), 1)
        points = [start]
        for _ in range(rng.randrange(1, 4)):
            points.append(points[-1] + timedelta(days=rng.choice([31, 59, 90, 92, 120])))
        for i, begin in enumerate(points):
            end = points[i + 1] if i + 1 < len(points) else (None if rng.random() < 0.6 else begin + timedelta(days=120))
            if end and rng.random() < 0.25:
                end += timedelta(days=rng.choice([15, 30]))  # overlaps the next version
            versions.append([policy, line, f"{policy}-v{i + 1}", day(begin), day(end) if end else "",
                             rng.choice(FIELDS["deductible"]), rng.choice(FIELDS["coinsurance_pct"]), rng.choice(FIELDS["limit"])])
        for j in range(rng.randrange(0, 4)):
            begin = start + timedelta(days=rng.randrange(0, 200))
            end = begin + timedelta(days=rng.choice([30, 60, 90])) if rng.random() < 0.6 else None
            other = rng.random() < 0.15
            for field in rng.sample(list(FIELDS), rng.choice([1, 1, 2])):
                endorsements.append([f"END-{policy[3:]}-{j + 1}", policy, ("auto" if line == "health" else "health") if other else line,
                                     day(begin), day(end) if end else "", field, rng.choice(FIELDS[field])])
        for _ in range(claims_per):
            when = rng.choice([day(date.fromisoformat(v[3])) for v in versions if v[0] == policy] +
                              [v[4] for v in versions if v[0] == policy and v[4]] +
                              [e[3] for e in endorsements if e[1] == policy] + [e[4] for e in endorsements if e[1] == policy and e[4]] +
                              [day(start + timedelta(days=rng.randrange(-20, 400)))])
            claims.append([policy, line if rng.random() < 0.9 else ("auto" if line == "health" else "health"), when])
    rng.shuffle(claims)
    claims = [[f"CLM-{1000 + 7 * i}", *c] for i, c in enumerate(claims)]
    return versions, endorsements, claims


def write(case, versions, endorsements, claims):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    for name, header, rows in [
        ("policy_versions.csv", ["policy", "line", "version", "effective_from", "effective_to", "deductible", "coinsurance_pct", "limit"], versions),
        ("endorsements.csv", ["endorsement", "policy", "line", "effective_from", "effective_to", "field", "new_value"], endorsements),
        ("claims.csv", ["claim", "policy", "line", "loss_date"], claims),
    ]:
        with (FILES / case / name).open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)


# Mistakes, each as the answer a mistaken reading gives.
def with_active(active):
    def run(case):
        saved = coverage._active
        coverage._active = active
        try:
            return answer(case)
        finally:
            coverage._active = saved
    return run


def inclusive_end(record, event):
    d = coverage._date(event.event_date)
    return (record.policy_id == event.policy_id and record.category == event.category
            and coverage._date(record.effective_from) <= d
            and (record.effective_to is None or d <= coverage._date(record.effective_to)))


def any_line(record, event):
    d = coverage._date(event.event_date)
    return (record.policy_id == event.policy_id and coverage._date(record.effective_from) <= d
            and (record.effective_to is None or d < coverage._date(record.effective_to)))


def transformed(change):
    def run(case):
        saved = timeline.coverage_input
        timeline.coverage_input = lambda c: change(saved(c))
        try:
            return answer(case)
        finally:
            timeline.coverage_input = saved
    return run


def newest_wins(given):
    """Overlapping versions: the one that started last is taken, by cutting the others off where it starts."""
    policies = []
    for p in given.policies:
        later = [q.effective_from for q in given.policies if q.policy_id == p.policy_id and q.category == p.category
                 and q.effective_from > p.effective_from and (p.effective_to is None or q.effective_from < p.effective_to)]
        policies.append(replace(p, effective_to=min(later)) if later else p)
    return replace(given, policies=policies)


def last_endorsement_wins(given):
    """Conflicting endorsements: the later one (by start date) replaces the earlier one's terms."""
    out = []
    for e in sorted(given.endorsements, key=lambda e: e.effective_from):
        out = [replace(o, effective_to=e.effective_from) if o.policy_id == e.policy_id and o.category == e.category
               and o.effective_from < e.effective_from and (o.effective_to is None or o.effective_to > e.effective_from)
               and {x.field for x in o.overrides} & {x.field for x in e.overrides} else o for o in out]
        out.append(e)
    return replace(given, endorsements=out)


MISTAKES = {
    "end dates read as inclusive": with_active(inclusive_end),
    "line of business ignored": with_active(any_line),
    "the newest of overlapping versions taken": transformed(newest_wins),
    "a later endorsement overrides an earlier one": transformed(last_endorsement_wins),
}
PROMPTS = {
    "001": "I'm closing out Q3 claims. Attached are our policy admin exports: policy_versions.csv, endorsements.csv and"
           " claims.csv. For each claim, which policy version applies and what are the deductible, coinsurance and limit"
           " on the loss date?",
    "002": "Can you work out the applicable terms for every claim in claims.csv? The policy versions and endorsements are"
           " in policy_versions.csv and endorsements.csv. Flag anything where the records don't give a clean answer.",
    "003": "Our auditors want to know which coverage terms applied to each of these claims (claims.csv), using the"
           " versions in policy_versions.csv with the endorsements in endorsements.csv applied.",
    "004": "New batch of claims to adjudicate in claims.csv. Please resolve each one against policy_versions.csv and"
           " endorsements.csv, same as last month.",
    "005": "Before we pay out on the attached claims I need the version and terms in force on each loss date."
           " The policy versions and endorsements exports from the admin system are attached too.",
}
SIZES = {"001": (3, 3), "002": (4, 3), "003": (3, 4), "004": (5, 2), "005": (4, 4)}
for case, prompt in PROMPTS.items():
    for seed in range(100000):
        rng = random.Random(seed * 31 + int(case))
        write(case, *scenario(rng, *SIZES[case]))
        lines = answer(case)
        kinds = {("no coverage" in x) + 2 * ("overlapping" in x) + 4 * ("conflicting" in x) for x in lines}
        flips = [label for label, mistake in MISTAKES.items() if mistake(case) != lines]
        if len(kinds) >= 3 and len(flips) >= 3:
            break
    files = {n: f"use-cases/files/{case}/{n}" for n in ("policy_versions.csv", "endorsements.csv", "claims.csv")}
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of pc-coverage-timeline: each claim\'s version and terms on its loss date."""\n\n'
        "from timeline import answer, check_answer\n\n"
        f'EXPECTED = answer("{case}")\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, "seed", seed, "| mistakes it catches:", flips)
    print("   ", answer(case))
for label, mistake in MISTAKES.items():
    found = [case for case in PROMPTS if mistake(case) != answer(case)]
    assert found, label
    print(f"{label}: changes cases {found}")
