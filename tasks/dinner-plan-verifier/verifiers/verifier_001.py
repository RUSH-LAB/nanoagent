"""Use case 001 of dinner-plan-verifier: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/dinner-plan-verifier/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'plan': {'kind': 'schedule',
          'steps': [{'step_id': 'assemble-pasta', 'start_minute': 1015, 'equipment_id': None},
                    {'step_id': 'bake-pasta', 'start_minute': 1030, 'equipment_id': 'oven-1'},
                    {'step_id': 'prep-bread', 'start_minute': 1060, 'equipment_id': None},
                    {'step_id': 'bake-bread', 'start_minute': 1070, 'equipment_id': 'oven-1'},
                    {'step_id': 'cook-beans', 'start_minute': 1072, 'equipment_id': 'burner-1'}]}}


def check(workspace):
    import json
    from pathlib import Path

    SERVING = 1080
    EARLIEST = 960
    OPTIMAL = 1015

    steps = {
        "assemble-pasta": {
            "duration": 15, "hands_on": True, "equipment": None,
            "temperature": None, "after": [], "allowed": (None,),
        },
        "bake-pasta": {
            "duration": 30, "hands_on": False, "equipment": "oven",
            "temperature": 375, "after": ["assemble-pasta"], "allowed": ("oven-1",),
        },
        "prep-bread": {
            "duration": 5, "hands_on": True, "equipment": None,
            "temperature": None, "after": [], "allowed": (None,),
        },
        "bake-bread": {
            "duration": 10, "hands_on": False, "equipment": "oven",
            "temperature": 425, "after": ["prep-bread"], "allowed": ("oven-1",),
        },
        "cook-beans": {
            "duration": 8, "hands_on": True, "equipment": "burner",
            "temperature": None, "after": [], "allowed": ("burner-1", "burner-2"),
        },
    }

    recipes = [
        {"name": "baked-pasta", "finish": "bake-pasta", "min_hold": 5, "max_hold": 25},
        {"name": "bread", "finish": "bake-bread", "min_hold": 0, "max_hold": 5},
        {"name": "beans", "finish": "cook-beans", "min_hold": 0, "max_hold": 5},
    ]

    transitions = {
        (375, 425): 10,
        (425, 375): 10,
        (375, 450): 15,
        (450, 375): 15,
        (425, 450): 5,
        (450, 425): 5,
    }

    def fail(message):
        return {"correct": False, "reason": message}

    def validate(schedule):
        submitted = {}
        lanes = {"cook": [], "oven-1": [], "burner-1": [], "burner-2": []}
        activities = []

        for item in schedule:
            if not isinstance(item, dict):
                return False, None, "Each step must be an object."
            key = item.get("step_id")
            if key not in steps:
                return False, None, f"Unknown step {key}."
            if key in submitted:
                return False, None, f"Step {key} appears more than once."

            step = steps[key]
            start = item.get("start_minute")
            if isinstance(start, bool) or not isinstance(start, int):
                return False, None, f"Step {key} start_minute must be an integer."
            end = start + step["duration"]
            if start < EARLIEST or end > SERVING:
                return False, None, f"Step {key} is outside the planning window."

            eq = item.get("equipment_id")
            if eq not in step["allowed"]:
                if step["allowed"] == (None,):
                    return False, None, f"Step {key} requires no equipment."
                return False, None, f"Step {key} requires one of {', '.join(step['allowed'])}."

            resources = []
            if step["hands_on"]:
                resources.append("cook")
            if eq is not None:
                resources.append(eq)

            activities.append({"start": start, "end": end})
            submitted[key] = activities[-1]
            for name in resources:
                lanes[name].append(key)

        for key in steps:
            if key not in submitted:
                return False, None, f"Missing required step {key}."

        for key, step in steps.items():
            for dep in step["after"]:
                if submitted[dep]["end"] > submitted[key]["start"]:
                    return False, None, f"Step {key} must follow {dep}."

        temperatures = {"oven-1": 425}
        for name, lane in lanes.items():
            available = EARLIEST
            temperature = temperatures.get(name)
            for key in sorted(lane, key=lambda key: submitted[key]["start"]):
                act = submitted[key]
                if act["start"] < available:
                    return False, None, f"Step {key} overlaps another step on {name}."

                target = steps[key]["temperature"]
                if name in temperatures and target is not None and target != temperature:
                    change = transitions[(temperature, target)]
                    change_start = act["start"] - change
                    if change_start < available:
                        return False, None, (
                            f"{name} needs {change} minutes to change from {temperature}°F "
                            f"to {target}°F before {key}."
                        )
                    activities.append({"start": change_start})
                    temperature = target

                available = act["end"]

        for recipe in recipes:
            finish_act = submitted[recipe["finish"]]
            finish = finish_act["end"]
            hold = SERVING - finish
            if not recipe["min_hold"] <= hold <= recipe["max_hold"]:
                return False, None, (
                    f"{recipe['name']} must finish {recipe['min_hold']}–{recipe['max_hold']} "
                    "minutes before serving."
                )

        submitted_start = min(act["start"] for act in activities)
        return True, submitted_start, None

    try:
        raw = (Path(workspace) / "answer.json").read_text(encoding="utf-8")
    except Exception:
        return fail("answer.json is missing or unreadable.")

    try:
        answer = json.loads(raw)
    except Exception:
        return fail("answer.json is not valid JSON.")

    if not isinstance(answer, dict):
        return fail("answer is not an object.")
    if "refused" in answer:
        return fail("Agent refused.")
    if "plan" not in answer:
        return fail("answer must contain a plan.")

    plan = answer["plan"]
    if not isinstance(plan, dict):
        return fail("plan must be an object.")

    kind = plan.get("kind")
    if kind == "infeasible":
        if plan.get("steps") is not None:
            return fail("An infeasibility claim must have null steps.")
        return fail("A feasible schedule starts at minute 1015.")
    if kind != "schedule":
        return fail("plan.kind must be 'schedule'.")

    schedule = plan.get("steps")
    if not isinstance(schedule, list):
        return fail("A schedule must include its steps.")

    ok, submitted_start, err = validate(schedule)
    if not ok:
        return fail(err)

    if submitted_start != OPTIMAL:
        lost = OPTIMAL - submitted_start
        return fail(
            f"Submitted start is minute {submitted_start}. "
            f"Optimal start is minute {OPTIMAL}, {lost} minutes later."
        )

    return {"correct": True, "reason": "Latest possible start."}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
