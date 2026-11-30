from collections import defaultdict
from itertools import permutations, product


def steps_for(fixture):
    return {step.id: step for recipe in fixture.recipes for step in recipe.steps}


def equipment_for(fixture):
    return {"oven": tuple(oven.id for oven in fixture.ovens), "burner": fixture.burners}


def transition_times(fixture):
    return {(item.before, item.after): item.duration for item in fixture.transitions}


def grade_schedule(fixture, schedule):
    steps = steps_for(fixture)
    equipment = equipment_for(fixture)
    lanes = {"cook": [], **{name: [] for names in equipment.values() for name in names}}
    submitted = {}
    activities = []
    for item in schedule:
        key = item.step_id
        if key not in steps:
            raise ValueError(f"Unknown step {key}.")
        if key in submitted:
            raise ValueError(f"Step {key} appears more than once.")
        step = steps[key]
        start = item.start_minute
        end = start + step.duration
        if start < fixture.earliest_minute or end > fixture.serving_minute:
            raise ValueError(f"Step {key} is outside the planning window.")
        allowed = equipment[step.equipment] if step.equipment else (None,)
        if item.equipment_id not in allowed:
            raise ValueError(f"Step {key} requires one of {', '.join(allowed) if step.equipment else 'no equipment'}.")
        resources = []
        if step.hands_on:
            resources.append("cook")
        if item.equipment_id:
            resources.append(item.equipment_id)
        activity = {"label": step.label, "start": start, "end": end, "resources": resources, "kind": "step"}
        activities.append(activity)
        submitted[key] = activity
        for name in resources:
            lanes[name].append(key)
    for key in steps:
        if key not in submitted:
            raise ValueError(f"Missing required step {key}.")
    for key, step in steps.items():
        for dependency in step.after:
            if submitted[dependency]["end"] > submitted[key]["start"]:
                raise ValueError(f"Step {key} must follow {dependency}.")
    temperatures = {oven.id: oven.initial_temperature for oven in fixture.ovens}
    transitions = transition_times(fixture)
    for name, lane in lanes.items():
        available = fixture.earliest_minute
        temperature = temperatures.get(name)
        for key in sorted(lane, key=lambda key: submitted[key]["start"]):
            activity = submitted[key]
            if activity["start"] < available:
                raise ValueError(f"Step {key} overlaps another step on {name}.")
            target = steps[key].temperature
            if name in temperatures and target != temperature:
                duration = transitions[temperature, target]
                change_start = activity["start"] - duration
                if change_start < available:
                    raise ValueError(
                        f"{name} needs {duration} minutes to change from {temperature}°F to {target}°F before {key}."
                    )
                activities.append(
                    {
                        "label": f"{temperature}°F → {target}°F",
                        "start": change_start,
                        "end": activity["start"],
                        "resources": [name],
                        "kind": "transition",
                    }
                )
                temperature = target
            available = activity["end"]
    finishes = {}
    for recipe in fixture.recipes:
        finish = submitted[recipe.finish]["end"]
        hold = fixture.serving_minute - finish
        if not recipe.min_hold <= hold <= recipe.max_hold:
            raise ValueError(f"{recipe.name} must finish {recipe.min_hold}–{recipe.max_hold} minutes before serving.")
        finishes[recipe.name] = finish
    return {
        "submitted_start": min(activity["start"] for activity in activities),
        "activities": sorted(activities, key=lambda activity: activity["start"]),
        "finishes": finishes,
        "lanes": list(lanes),
        "serving_minute": fixture.serving_minute,
    }


def orders(fixture, steps):
    equipment = equipment_for(fixture)
    for assignment in product(*(equipment[step.equipment] if step.equipment else (None,) for step in steps.values())):
        lanes = defaultdict(list)
        for (key, step), resource in zip(steps.items(), assignment, strict=True):
            if resource:
                lanes[resource].append(key)
            if step.hands_on:
                lanes["cook"].append(key)
        for sequences in product(*(permutations(lane) for lane in lanes.values())):
            yield zip(lanes, sequences, strict=True)


def earliest_starts(lower, upper, edges):
    # Every constraint is start[b] >= start[a] + lag. Relaxing from the lower
    # bounds yields the componentwise earliest solution or detects a cycle.
    starts = lower.copy()
    for _ in starts:
        changed = False
        for before, after, lag in edges:
            required = starts[before] + lag
            if required > upper[after]:
                return None
            if required > starts[after]:
                starts[after] = required
                changed = True
        if not changed:
            return starts
    return None


def optimal_start(fixture):
    steps = steps_for(fixture)
    serving = fixture.serving_minute
    transitions = transition_times(fixture)
    temperatures = {oven.id: oven.initial_temperature for oven in fixture.ovens}
    upper = {key: serving - step.duration for key, step in steps.items()}
    finish_lower = {}
    for recipe in fixture.recipes:
        upper[recipe.finish] -= recipe.min_hold
        finish_lower[recipe.finish] = serving - recipe.max_hold - steps[recipe.finish].duration
    dependencies = [(before, key, steps[before].duration) for key, step in steps.items() for before in step.after]

    best = None
    for order in orders(fixture, steps):
        edges = dependencies.copy()
        initial_changes = {}
        for resource, sequence in order:
            temperature = temperatures.get(resource)
            previous = None
            for key in sequence:
                change = 0
                if resource in temperatures:
                    target = steps[key].temperature
                    if target != temperature:
                        change = transitions[temperature, target]
                    temperature = target
                if previous is not None:
                    edges.append((previous, key, steps[previous].duration + change))
                elif change:
                    initial_changes[key] = change
                previous = key

        # With the lane orders fixed, feasibility is monotone in the required
        # start. Search integer thresholds and keep the best across all orders.
        low = fixture.earliest_minute if best is None else best + 1
        high = min(upper.values())
        while low <= high:
            threshold = (low + high) // 2
            lower = {
                key: max(threshold + initial_changes.get(key, 0), finish_lower.get(key, threshold)) for key in steps
            }
            if all(lower[key] <= upper[key] for key in steps) and earliest_starts(lower, upper, edges) is not None:
                best = threshold
                low = threshold + 1
            else:
                high = threshold - 1
    return best
