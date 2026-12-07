"""Prints each dinner case's latest start and checks that every misread rule changes some case's answer.
Run from tasks/dinner-plan-verifier/verifiers."""

import sys
from dataclasses import replace

sys.path.insert(0, ".")
from dinner import COLD, answer, dinner, dish, step  # noqa: E402

COLD_CHANGES = {(COLD, 350): 13, (COLD, 375): 13, (COLD, 400): 15, (COLD, 425): 17, (COLD, 450): 20,
                (350, 375): 5, (350, 400): 7, (350, 425): 9, (350, 450): 11, (375, 400): 5, (375, 425): 7,
                (375, 450): 9, (400, 425): 5, (400, 450): 7, (425, 450): 5}

CASES = {
    "001": dinner([
        dish("chicken", [step("prep chicken", 15, True), step("roast chicken", 70, False, oven=425, after=["prep chicken"])],
             hold=(10, 30)),
        dish("mash", [step("peel potatoes", 15, True), step("boil potatoes", 20, False, burner=True, after=["peel potatoes"]),
                      step("mash potatoes", 5, True, after=["boil potatoes"])], hold=(0, 15)),
        dish("gravy", [step("make gravy", 10, True, burner=True)], hold=(0, 5)),
    ], serve="18:30", earliest="14:00", changes=COLD_CHANGES),
    "002": dinner([
        dish("lasagna", [step("assemble lasagna", 25, True), step("bake lasagna", 45, False, oven=375, after=["assemble lasagna"])],
             hold=(10, 20)),
        dish("salad", [step("make salad", 10, True)], hold=(0, 30)),
    ], serve="18:30", earliest="17:15", changes=COLD_CHANGES),
    "003": dinner([
        dish("salmon", [step("marinate salmon", 10, True), step("bake salmon", 15, False, oven=400, after=["marinate salmon"])],
             hold=(0, 5)),
        dish("bread", [step("shape rolls", 15, True), step("bake rolls", 20, False, oven=450, after=["shape rolls"])],
             hold=(0, 20)),
        dish("rice", [step("rinse rice", 5, True), step("simmer rice", 20, False, burner=True, after=["rinse rice"])],
             hold=(0, 10)),
        dish("asparagus", [step("blanch asparagus", 6, True, burner=True)], hold=(0, 5)),
    ], serve="19:00", earliest="17:00", ovens=2, changes=COLD_CHANGES),
    "004": dinner([
        dish("rice", [step("simmer rice", 40, False, burner=True)], hold=(0, 10)),
        dish("tofu", [step("cut tofu", 5, True), step("braise tofu", 40, False, burner=True, after=["cut tofu"])],
             hold=(0, 10)),
        dish("greens", [step("wash greens", 5, True), step("stir-fry greens", 10, True, burner=True, after=["wash greens"])],
             hold=(0, 5)),
    ], serve="19:30", earliest="17:00", burners=2),
    "005": dinner([
        dish("pork", [step("sear pork", 10, True, burner=True), step("roast pork", 35, False, oven=400, after=["sear pork"])],
             hold=(10, 20)),
        dish("apples", [step("slice apples", 10, True), step("bake apples", 25, False, oven=350, after=["slice apples"])],
             hold=(0, 60)),
        dish("polenta", [step("stir polenta", 25, True, burner=True)], hold=(0, 5)),
    ], serve="18:00", earliest="16:30", changes=COLD_CHANGES),
}


def mutate(fixture, mistake):
    recipes = fixture.recipes
    if mistake == "cook_multitasks":
        recipes = [replace(r, steps=[replace(s, hands_on=False) for s in r.steps]) for r in recipes]
    if mistake == "no_rest_window":
        recipes = [replace(r, min_hold=0, max_hold=120) for r in recipes]
    fixture = replace(fixture, recipes=recipes)
    if mistake == "no_preheat":
        fixture = replace(fixture, transitions=[replace(t, duration=0) for t in fixture.transitions])
    if mistake == "no_start_limit":
        fixture = replace(fixture, earliest_minute=0)
    if mistake == "oven_shared":
        fixture = replace(fixture, ovens=[replace(fixture.ovens[0], id=f"oven-{n}") for n in range(1, 5)])
    if mistake == "burners_unlimited":
        fixture = replace(fixture, burners=[f"burner-{n}" for n in range(1, 6)])
    return fixture


MISTAKES = ["cook_multitasks", "no_rest_window", "no_preheat", "no_start_limit", "oven_shared", "burners_unlimited"]
caught = {m: [] for m in MISTAKES}
for case, fixture in CASES.items():
    right = answer(fixture)
    print(case, right)
    for m in MISTAKES:
        if answer(mutate(fixture, m)) != right:
            caught[m].append(case)
print(caught)
