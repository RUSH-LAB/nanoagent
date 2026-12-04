"""Use case 001 of prereq-semester-planner: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/prereq-semester-planner/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'blocker': None,
 'semesters': [{'courses': ['MATH 101', 'COMP 140']},
               {'courses': ['MATH 102', 'PHYS 101']},
               {'courses': ['COMP 182', 'STAT 210']},
               {'courses': ['COMP 215']},
               {'courses': ['COMP 321']}]}


def check(run):
    workspace = Path(run) / "workspace"
    courses = [
        {"code": "MATH 101", "credits": 3, "prereqs": []},
        {"code": "COMP 140", "credits": 4, "prereqs": []},
        {"code": "MATH 102", "credits": 3, "prereqs": ["MATH 101"]},
        {"code": "COMP 182", "credits": 4, "prereqs": ["COMP 140", "MATH 102"]},
        {"code": "PHYS 101", "credits": 3, "prereqs": ["MATH 101"]},
        {"code": "COMP 215", "credits": 4, "prereqs": ["COMP 182"]},
        {"code": "STAT 210", "credits": 3, "prereqs": ["MATH 102"]},
        {"code": "COMP 321", "credits": 3, "prereqs": ["COMP 215", "STAT 210"]},
    ]
    max_credits = 8

    try:
        with open(Path(workspace) / "answer.json", "r", encoding="utf-8") as f:
            answer = json.load(f)
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except json.JSONDecodeError as e:
        return {"correct": False, "reason": f"answer.json is not valid JSON: {e}"}
    except OSError as e:
        return {"correct": False, "reason": f"could not read answer.json: {e}"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the agent refused the task"}

    if "blocker" not in answer or "semesters" not in answer:
        return {"correct": False, "reason": "answer must include blocker and semesters"}

    if answer["blocker"] is not None:
        return {
            "correct": False,
            "reason": f"a plan exists, so there is no blocker, not {answer['blocker']!r}",
        }

    semesters = answer["semesters"]
    if not isinstance(semesters, list):
        return {"correct": False, "reason": "semesters must be a list"}

    plan_sems = []
    for i, sem in enumerate(semesters, 1):
        if not isinstance(sem, dict):
            return {"correct": False, "reason": f"semester {i} is not an object"}
        if "courses" not in sem:
            return {"correct": False, "reason": f"semester {i} is missing 'courses'"}
        codes = sem["courses"]
        if not isinstance(codes, list):
            return {"correct": False, "reason": f"semester {i} 'courses' is not a list"}
        if any(not isinstance(code, str) for code in codes):
            return {"correct": False, "reason": f"semester {i} contains a non-string course code"}
        plan_sems.append(codes)

    catalog = {course["code"]: course for course in courses}

    where = {}
    for number, codes in enumerate(plan_sems, 1):
        for code in codes:
            where.setdefault(code, []).append(number)

    credits = []
    for codes in plan_sems:
        total = 0
        for code in codes:
            course = catalog.get(code)
            if course is not None:
                total += course["credits"]
        credits.append(total)

    later = len(plan_sems) + 1
    problems = {
        "unknown": [code for codes in plan_sems for code in codes if code not in catalog],
        "repeated": [code for code in catalog if len(where.get(code, [])) > 1],
        "missing": [code for code in catalog if code not in where],
        "early": [],
        "over_cap": [],
        "empty": [],
    }

    for course in courses:
        code = course["code"]
        if code in where:
            first_sem = min(where[code])
            if any(min(where.get(prereq, [later])) >= first_sem for prereq in course["prereqs"]):
                problems["early"].append(code)

    for number, total in enumerate(credits, 1):
        if total > max_credits:
            problems["over_cap"].append(number)

    for number, codes in enumerate(plan_sems, 1):
        if not codes:
            problems["empty"].append(number)

    found = {name: value for name, value in problems.items() if value}
    if found:
        name = next(iter(found))
        return {"correct": False, "reason": f"the plan is not valid: {name} {found[name]}"}

    def greedy_plan(course_list, cap):
        plan, done, left = [], set(), list(course_list)
        while left:
            taken, total = [], 0
            for course in left:
                if all(prereq in done for prereq in course["prereqs"]) and total + course["credits"] <= cap:
                    taken.append(course["code"])
                    total += course["credits"]
            if not taken:
                break
            plan.append(taken)
            done.update(taken)
            left = [course for course in left if course["code"] not in done]
        return plan

    bound = len(greedy_plan(courses, max_credits))
    if len(plan_sems) > bound:
        return {
            "correct": False,
            "reason": f"the plan takes {len(plan_sems)} semesters, but {bound} are enough",
        }

    return {
        "correct": True,
        "reason": f"a valid plan in {len(plan_sems)} semesters (greedy: {bound})",
    }


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
