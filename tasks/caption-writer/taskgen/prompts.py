"""Writes caption-writer's five use cases and their verifiers. Run from the repo root."""

import json
from pathlib import Path

TASK = Path("tasks/caption-writer")
# case: (prompt, the clue's sprite, the decoy)
CASES = {
    "001": ("I'm making a little pixel puzzle game. Each level shows two sprites and a clue, and the player taps the "
            "sprite the clue describes. Level 1 is mushroom_a.png against mushroom_b.png, and the clue should point "
            "to mushroom_a. Can you write it?", "mushroom_a.png", "mushroom_b.png"),
    "002": ("next level for the game: the right answer is cat_night.png, the decoy is cat_firefly.png. need a clue",
            "cat_night.png", "cat_firefly.png"),
    "003": ("Here are rocket_2.png and rocket_3.png from my game's level folder. The player should end up picking "
            "rocket_2. What clue should the level show?", "rocket_2.png", "rocket_3.png"),
    "004": ("One more level. heart_broken.png is the answer and heart_whole.png is the trap. Give me a clue that "
            "only fits the broken heart.", "heart_broken.png", "heart_whole.png"),
    "005": ("My artist just sent tree_summer.png and tree_apple.png for the autumn level. The clue has to lead "
            "players to tree_summer. Could you write one the game's clue parser will accept?",
            "tree_summer.png", "tree_apple.png"),
}
VERIFIER = '''"""Use case {case} of caption-writer: a clue true of {clue} and false of {decoy}."""

from sprites import check_clue, expected

EXPECTED = expected("{case}", "{clue}", "{decoy}")


def check(run):
    return check_clue(run, "{case}", "{clue}", "{decoy}")
'''

for case, (prompt, clue, decoy) in CASES.items():
    files = {name: f"use-cases/files/{case}/{name}" for name in (clue, decoy)}
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, clue=clue, decoy=decoy),
                                                            encoding="utf-8")
