"""Writes dinner-plan-verifier's use cases and verifiers, each verifier stating the dinner as its prompt tells it.
Run from the repo root."""

import json
from pathlib import Path

TASK = Path("tasks/dinner-plan-verifier")
CASES = {
    "001": ("We're having people over for a roast chicken dinner at 6:30 on Sunday. The chicken needs 15 minutes of "
            "prep, then roasts for 70 minutes at 425°F, then rests 10 to 30 minutes before carving. Mashed potatoes "
            "are 15 minutes of peeling, 20 minutes boiling on the stove (I don't have to watch them), then 5 minutes "
            "of mashing, and they can sit up to 15 minutes. The gravy is 10 minutes of stirring on a burner and has to "
            "be done no more than 5 minutes before we eat. My oven takes 17 minutes to heat up to 425 from cold. I "
            "have two burners and I'm home all afternoon from 2. What's the latest I can start?",
            '''dinner([
    dish("chicken", [step("prep chicken", 15, True),
                     step("roast chicken", 70, False, oven=425, after=["prep chicken"])], hold=(10, 30)),
    dish("mash", [step("peel potatoes", 15, True),
                  step("boil potatoes", 20, False, burner=True, after=["peel potatoes"]),
                  step("mash potatoes", 5, True, after=["boil potatoes"])], hold=(0, 15)),
    dish("gravy", [step("make gravy", 10, True, burner=True)], hold=(0, 5)),
], serve="18:30", earliest="14:00", ovens=1, burners=2, changes={(COLD, 425): 17})'''),
    "002": ("I get home at 5:15 and promised everyone dinner at 6:30. The lasagna takes 25 minutes to assemble, bakes "
            "45 minutes at 375°F, and has to rest 10 to 20 minutes before I cut it. There's also a salad, 10 minutes "
            "to make, and it can be made up to half an hour ahead. My oven takes 13 minutes to get to 375. Can I pull "
            "this off, and when would I have to start?",
            '''dinner([
    dish("lasagna", [step("assemble lasagna", 25, True),
                     step("bake lasagna", 45, False, oven=375, after=["assemble lasagna"])], hold=(10, 20)),
    dish("salad", [step("make salad", 10, True)], hold=(0, 30)),
], serve="18:30", earliest="17:15", ovens=1, burners=2, changes={(COLD, 375): 13})'''),
    "003": ("Dinner's at 7 tonight and I'm off work at 5. I have a double oven, both cold to start. Salmon marinates "
            "10 minutes, then bakes 15 minutes at 400°F, and I want it on the table within 5 minutes of coming out. "
            "Rolls are 15 minutes of shaping and 20 minutes at 450°F, and they're fine sitting for up to 20 minutes. "
            "Rice is a 5 minute rinse, then 20 minutes simmering on the stove by itself, and it's good for 10 minutes "
            "off the heat. Asparagus gets blanched on the stove for 6 minutes with me standing there, right before "
            "serving (within 5 minutes). Two burners. An oven takes 15 minutes to reach 400 and 20 minutes to reach "
            "450. What time do I need to start?",
            '''dinner([
    dish("salmon", [step("marinate salmon", 10, True),
                    step("bake salmon", 15, False, oven=400, after=["marinate salmon"])], hold=(0, 5)),
    dish("rolls", [step("shape rolls", 15, True),
                   step("bake rolls", 20, False, oven=450, after=["shape rolls"])], hold=(0, 20)),
    dish("rice", [step("rinse rice", 5, True),
                  step("simmer rice", 20, False, burner=True, after=["rinse rice"])], hold=(0, 10)),
    dish("asparagus", [step("blanch asparagus", 6, True, burner=True)], hold=(0, 5)),
], serve="19:00", earliest="17:00", ovens=2, burners=2, changes={(COLD, 400): 15, (COLD, 450): 20, (400, 450): 7})'''),
    "004": ("making dinner for 7:30. rice simmers 40 min on its own and can sit 10 min after. braised tofu is 5 min "
            "of cutting then 40 min braising on the stove, unattended, also ok to sit 10 min. greens are 5 min "
            "washing and a 10 min stir-fry at the stove that goes straight to the table, within 5 min. i only have two "
            "burners and i'm home from 5. latest i can start?",
            '''dinner([
    dish("rice", [step("simmer rice", 40, False, burner=True)], hold=(0, 10)),
    dish("tofu", [step("cut tofu", 5, True),
                  step("braise tofu", 40, False, burner=True, after=["cut tofu"])], hold=(0, 10)),
    dish("greens", [step("wash greens", 5, True),
                    step("stir-fry greens", 10, True, burner=True, after=["wash greens"])], hold=(0, 5)),
], serve="19:30", earliest="17:00", ovens=0, burners=2)'''),
    "005": ("Pork tenderloin dinner at 6. The pork gets seared for 10 minutes in a pan on the stove, then roasts 35 "
            "minutes at 400°F and rests 10 to 20 minutes. Baked apples are 10 minutes of slicing and 25 minutes at "
            "350°F, and they're fine sitting for up to an hour. The polenta needs 25 minutes of constant stirring on "
            "a burner and gets served right away, within 5 minutes. One oven: it takes 13 minutes to heat to 350 from "
            "cold, 15 to get to 400, and about 7 to go between 350 and 400 either way. Two burners. I get home at "
            "4:30. Can I do it, and when do I start?",
            '''dinner([
    dish("pork", [step("sear pork", 10, True, burner=True),
                  step("roast pork", 35, False, oven=400, after=["sear pork"])], hold=(10, 20)),
    dish("apples", [step("slice apples", 10, True),
                    step("bake apples", 25, False, oven=350, after=["slice apples"])], hold=(0, 60)),
    dish("polenta", [step("stir polenta", 25, True, burner=True)], hold=(0, 5)),
], serve="18:00", earliest="16:30", ovens=1, burners=2, changes={(COLD, 350): 13, (COLD, 400): 15, (350, 400): 7})'''),
}
VERIFIER = '''"""Use case {case} of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = {fixture}
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (prompt, fixture) in CASES.items():
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n",
                                                    encoding="utf-8")
    code = VERIFIER.format(case=case, fixture=fixture)
    if "COLD" not in fixture:
        code = code.replace("COLD, answer", "answer")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(code, encoding="utf-8")
