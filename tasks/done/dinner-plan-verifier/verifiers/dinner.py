"""What every dinner-plan-verifier verifier shares: the dinner built in the student's types as the prompt tells it,
the student's exact search for the latest start (schedule.optimal_start), and the reply's Start line checked."""

import json
import re
from pathlib import Path

from contract import InspectDinnerOutput, Oven, Recipe, Step, Transition
from schedule import optimal_start

COLD = 70  # an oven that is off sits at room temperature, in °F


def minute(clock):
    hours, minutes = clock.split(":")
    return int(hours) * 60 + int(minutes)


def step(name, minutes, cook, oven=None, burner=False, after=()):
    """A step: how long, whether it needs the cook's hands, and the oven temperature or burner it runs on."""
    return Step(id=name, label=name, duration=minutes, after=list(after), hands_on=cook,
                equipment="oven" if oven else "burner" if burner else None, temperature=oven)


def dish(name, steps, hold=(0, 0)):
    """A dish whose last step must end between hold[0] and hold[1] minutes before serving."""
    return Recipe(name=name, steps=steps, finish=steps[-1].id, min_hold=hold[0], max_hold=hold[1])


def dinner(dishes, serve, earliest, ovens=1, burners=2, changes=None):
    """changes: {(from °F, to °F): minutes}, each applying both ways; COLD is a cold oven's temperature."""
    transitions = []
    for (one, other), minutes in (changes or {}).items():
        transitions += [Transition(before=one, after=other, duration=minutes),
                        Transition(before=other, after=one, duration=minutes)]
    return InspectDinnerOutput(
        recipes=dishes, ovens=[Oven(id=f"oven-{n}", initial_temperature=COLD) for n in range(1, ovens + 1)],
        burners=[f"burner-{n}" for n in range(1, burners + 1)], transitions=transitions,
        earliest_minute=minute(earliest), serving_minute=minute(serve))


def answer(fixture):
    start = optimal_start(fixture)
    return ["Start: not possible" if start is None else f"Start: {start // 60:02d}:{start % 60:02d}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": f"the answer is {expected[0]}"}
