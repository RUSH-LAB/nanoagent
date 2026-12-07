"""Writes degree-audit-checker's five cases: an unofficial transcript (the student's seeded transcript) and the degree
requirements page (the student's PROGRAMS), as the student copied them into text files; picks seeds where the
audit is the same under every best placement and where plausible mistakes change it; checks every mistake changes
some case. <repo>/.venv/bin/python gen.py <repo>"""

import itertools
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/degree-audit-checker"
sys.path.insert(0, str(TASK / "verifiers"))
import catalog  # noqa: E402
import degree  # noqa: E402

PROGRAMS = {k: v for k, v in catalog.PROGRAMS.items()}
COURSES = dict(catalog.COURSES)
WORDS = {1: "one", 2: "two", 3: "three", 4: "four"}


def requirements_text(program):
    p = PROGRAMS[program]
    out = [f"{p['name']}: Degree Requirements", "",
           f"Students must earn at least {catalog.TOTAL_CREDITS} credit hours. Each course may be used toward only one "
           "requirement below. Courses used toward a requirement must be passed with a C- or better, except where any "
           "passing grade is accepted.", ""]
    for r in p["requirements"]:
        rule = ("complete all of these" if r["kind"] == "all" else f"complete {WORDS[r['needed']]} of these"
                if r["kind"] == "choose" else f"{r['needed']} credit hours from these")
        out.append(f"{r['title']} ({rule}, {'C- or better' if r['min_grade'] == 'C-' else 'any passing grade'})")
        out += [f"  {c} {COURSES[c][0]} ({COURSES[c][1]})" for c in r["courses"]]
        out.append("")
    return "\n".join(out)


def transcript_text(name, program, rows):
    out = ["Unofficial Transcript", f"Name: {name}", f"Program: {PROGRAMS[program]['name']}", ""]
    term = None
    for t, course, grade in rows:
        if t != term:
            out += ([""] if term else []) + [t]
            term = t
        out.append(f"  {course:<9} {COURSES[course][0]:<36} {COURSES[course][1]:>2}   {grade}")
    return "\n".join(out) + "\n"


def lines_for(program, rows, *, placement="best", grade_rule="best", p_anywhere=False, no_min=False,
              credit_rule="best", ignore_total=False):
    reqs = PROGRAMS[program]["requirements"]
    order = catalog.GRADES
    if grade_rule == "best":
        best = {}
        for _, c, g in rows:
            if c not in best or order.index(g) < order.index(best[c]):
                best[c] = g
    else:
        best = {c: g for _, c, g in rows}  # the latest attempt

    def ok(g, m):
        if g in ("F", "W"):
            return False
        if g == "P":
            return p_anywhere or m == "D-"
        return no_min or order.index(g) <= order.index(m)

    def miss(r, applied):
        return max(0, r["needed"] - (sum(COURSES[c][1] for c in applied) if r["kind"] == "credits" else len(applied)))

    elig = {c: [r["title"] for r in reqs if c in r["courses"] and ok(g, r["min_grade"])] for c, g in best.items()}
    results = set()
    shared = sorted(c for c, ids in elig.items() if len(ids) > 1)
    options = [[ids[0]] for ids in (elig[c] for c in shared)] if placement == "first" else [elig[c] for c in shared]
    scored = []
    for homes in itertools.product(*options):
        placed = {r["title"]: [c for c in r["courses"] if elig.get(c) == [r["title"]]] for r in reqs}
        for c, h in zip(shared, homes):
            placed[h].append(c)
        scored.append((sum(miss(r, placed[r["title"]]) == 0 for r in reqs), placed))
    top = max(s for s, _ in scored)
    if credit_rule == "best":
        credits = sum(COURSES[c][1] for c, g in best.items() if g not in ("F", "W"))
    else:  # every passed attempt, retakes counted again
        credits = sum(COURSES[c][1] for _, c, g in rows if g not in ("F", "W"))
    for s, placed in scored:
        if s != top:
            continue
        out = []
        for r in reqs:
            m = miss(r, placed[r["title"]])
            unit = "credit" if r["kind"] == "credits" else "course"
            out.append(f"{r['title']}: " + ("complete" if m == 0 else f"missing {m} {unit}{'s' if m > 1 else ''}"))
        ready = top == len(reqs) and (ignore_total or credits >= catalog.TOTAL_CREDITS)
        results.add(tuple(out + [f"Credits: {credits}", f"Can graduate: {'yes' if ready else 'no'}"]))
    return results


MISTAKES = {
    "each shared course in its first requirement": {"placement": "first"},
    "the latest attempt, not the best": {"grade_rule": "latest"},
    "P counted where C- is needed": {"p_anywhere": True},
    "minimum grade ignored": {"no_min": True},
    "retakes' credits counted again": {"credit_rule": "every"},
    "the credit total ignored": {"ignore_total": True},
}


def traps(program, rows):
    right = lines_for(program, rows)
    if len(right) != 1:
        return None
    return {m for m, kw in MISTAKES.items() if lines_for(program, rows, **kw) != right}


# Each case: program, a predicate on (expected lines, traps) to pick its seed, the student's name, the prompt.
CASES = {
    "001": ("cs-bs", lambda lines, t: lines[-1] == "Can graduate: yes" and "each shared course in its first requirement" in t,
            "Maya Okonkwo",
            "I'm a senior in computer science and I want to make sure I'm actually done before I apply to graduate. "
            "I've attached my unofficial transcript and the degree requirements page. Can you audit me?"),
    "002": ("cs-bs", lambda lines, t: lines[-1] == "Can graduate: no" and "P counted where C- is needed" in t
            and sum("missing" in x for x in lines) <= 2, "Daniel Reyes",
            "can you check what I still need for my CS degree? transcript and requirements attached"),
    "003": ("data-science-ba", lambda lines, t: "minimum grade ignored" in t and "each shared course in its first requirement" in t,
            "Priya Natarajan",
            "Hi! My advisor is away and I'm planning my last semester. Here's my transcript and the data science "
            "degree requirements. What's left for me, and could I graduate as things stand?"),
    "004": ("data-science-ba", lambda lines, t: "retakes' credits counted again" in t and "the latest attempt, not the best" in t,
            "Tom Becker",
            "I retook a couple of classes along the way and I'm not sure how they count. Could you go through my "
            "transcript against the data science requirements and tell me where I stand?"),
    "005": ("cs-bs", lambda lines, t: "the credit total ignored" in t, "Lena Park",
            "Pretty sure I've finished every requirement for the CS major. Can you confirm from my transcript and the "
            "requirements page that I can graduate in May?"),
}

VERIFIER = '''"""Use case {n} of degree-audit-checker: the student's seeded transcript {seed} for {program}."""

from degree import audit, check_audit

EXPECTED = audit("{n}")


def check(run):
    return check_audit(run, EXPECTED)
'''

caught = {m: [] for m in MISTAKES}
used = set()
for n, (program, want, name, prompt) in CASES.items():
    for seed in range(1, 20000):
        if (program, seed) in used:
            continue
        rows = catalog.transcript(seed, program)
        found = traps(program, rows)
        if found is None:
            continue
        (lines,) = lines_for(program, rows)
        if want(list(lines), found):
            break
    else:
        raise SystemExit(f"no seed for {n}")
    used.add((program, seed))
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "requirements.txt").write_text(requirements_text(program), encoding="utf-8")
    (folder / "transcript.txt").write_text(transcript_text(name, program, rows), encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, seed=seed, program=program), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"transcript.txt": f"use-cases/files/{n}/transcript.txt",
                      "requirements.txt": f"use-cases/files/{n}/requirements.txt"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    expected = degree.audit(n)
    catalog.PROGRAMS.clear()
    catalog.PROGRAMS.update(PROGRAMS)
    catalog.COURSES.clear()
    catalog.COURSES.update(COURSES)
    assert tuple(expected) == lines, (n, expected, lines)
    for m in found:
        caught[m].append(n)
    print(n, program, seed, sorted(found), *expected, sep="\n  ")
bad = False
for m, cases in caught.items():
    print(f"{m:46} {' '.join(cases) or 'NONE'}")
    bad |= not cases
sys.exit(1 if bad else 0)
