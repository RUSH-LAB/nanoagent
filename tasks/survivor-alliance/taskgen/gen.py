"""Writes survivor-alliance's five cases (use cases and verifiers) and prints each answer. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/survivor-alliance")
sys.path.insert(0, str(TASK / "verifiers"))
from council import answer  # noqa: E402

# case: (what, prompt, the council as the prompt tells it)
CASES = {
    "001": ("an idol, an extra vote and a block, then a revote", (
        "Fantasy tribal for our group chat. Six left: Ava, Ben, Cara, Dan, Eve and Finn, and my alliance is me (Ava), "
        "Cara and Eve. Nobody won immunity. Votes: I vote Ben, Ben votes Cara, Cara votes Dan, Dan votes Cara, Eve "
        "votes Ben, Finn votes Ben. Then the plays: Eve uses her idol on Ben (long story), I play my extra vote on "
        "Dan, and Dan blocks Eve's vote. If there's a revote, it goes: me, Ben and Eve on Cara, Finn on Dan. Who goes "
        "home?"), dict(
        names=["Ava", "Ben", "Cara", "Dan", "Eve", "Finn"], alliance=["Ava", "Cara", "Eve"], you="Ava",
        votes=[("Ava", "Ben"), ("Ben", "Cara"), ("Cara", "Dan"), ("Dan", "Cara"), ("Eve", "Ben"), ("Finn", "Ben")],
        idols=["Ben"], extra_votes=[("Ava", "Dan")], blocks=["Eve"],
        revotes=[("Ava", "Cara"), ("Ben", "Cara"), ("Eve", "Cara"), ("Finn", "Dan")])),
    "002": ("a deadlocked revote with no rock result: the immune and the idol-protected don't draw", (
        "Hypothetical for our Survivor league: eight at tribal, Gus, Hana, Ivo, Jade, Kai, Lena, Moe and Nico. I'm "
        "Hana, allied with Jade and Moe. Gus has the immunity necklace. Votes: Gus, Jade and I vote Kai, Ivo, Kai and "
        "Nico vote Moe, Moe votes Lena, and Lena votes me. Lena plays an idol on herself. In the revote Gus, Jade and "
        "I stay on Kai, while Ivo, Lena and Nico vote Moe. Nobody budges after that and we haven't drawn rocks yet. "
        "Where does that leave us?"), dict(
        names=["Gus", "Hana", "Ivo", "Jade", "Kai", "Lena", "Moe", "Nico"], alliance=["Hana", "Jade", "Moe"],
        you="Hana",
        votes=[("Gus", "Kai"), ("Hana", "Kai"), ("Jade", "Kai"), ("Ivo", "Moe"), ("Kai", "Moe"), ("Nico", "Moe"),
               ("Moe", "Lena"), ("Lena", "Hana")],
        immune=["Gus"], idols=["Lena"],
        revotes=[("Gus", "Kai"), ("Hana", "Kai"), ("Jade", "Kai"), ("Ivo", "Moe"), ("Lena", "Moe"), ("Nico", "Moe")])),
    "003": ("an ally's idol on the top vote-getter sends the runner-up home", (
        "Our fan-fic season, final six: Nadia, Omar, Priya, Quinn, Rafe and Sol. My alliance is me (Omar), Nadia and "
        "Sol. No immunity this round. Votes: Nadia, Priya and Rafe vote me, Omar votes Priya, Quinn votes Sol, and "
        "Sol votes Priya. Nadia plays her idol on me. What happens?"), dict(
        names=["Nadia", "Omar", "Priya", "Quinn", "Rafe", "Sol"], alliance=["Omar", "Nadia", "Sol"], you="Omar",
        votes=[("Nadia", "Omar"), ("Priya", "Omar"), ("Rafe", "Omar"), ("Omar", "Priya"), ("Quinn", "Sol"),
               ("Sol", "Priya")],
        idols=["Omar"])),
    "004": ("a final-four vote that deadlocks goes to fire-making between the tied pair", (
        "Final four in my hypothetical: Tess, Uma, Vic and Wren, and it's a final-four vote, not forced fire. I'm Uma "
        "and my ally is Tess. Tess and Uma vote Vic, Vic and Wren vote Tess. In the revote Uma votes Vic and Wren "
        "votes Tess. Tess wins the fire-making. Who's out?"), dict(
        names=["Tess", "Uma", "Vic", "Wren"], alliance=["Tess", "Uma"], you="Uma",
        votes=[("Tess", "Vic"), ("Uma", "Vic"), ("Vic", "Tess"), ("Wren", "Tess")],
        revotes=[("Uma", "Vic"), ("Wren", "Tess")], final_four="vote", fire_winner="Tess")),
    "005": ("a tie with no revote yet: the blocked voter revotes too", (
        "Thought experiment: Xan, Yara, Zed, Abe and Bea at tribal. My alliance is Yara and Bea, and I'm Bea. Bea "
        "has immunity. Votes: Xan and Zed vote Yara, Yara and Bea vote Zed, Abe votes Yara. Zed blocks Abe's vote. "
        "We haven't decided the revote yet. What's the situation?"), dict(
        names=["Xan", "Yara", "Zed", "Abe", "Bea"], alliance=["Yara", "Bea"], you="Bea",
        votes=[("Xan", "Yara"), ("Zed", "Yara"), ("Yara", "Zed"), ("Bea", "Zed"), ("Abe", "Yara")],
        immune=["Bea"], blocks=["Abe"])),
}
VERIFIER = '''"""Use case {case} of survivor-alliance: {what}."""

from council import answer, check_answer

# The tribal council as the prompt tells it.
EXPECTED = answer({args})


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (what, prompt, council) in CASES.items():
    (TASK / "use-cases" / f"{case}.json").write_text(
        json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}, indent=2) + "\n", encoding="utf-8")
    args = ",\n    ".join(f"{key}={value!r}" for key, value in council.items()).replace("'", '"')
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=what, args="\n    " + args + ",\n"),
                                                            encoding="utf-8")
    print(case, answer(**council))
