"""Writes ce52-grid-game-replay-validator's five use cases and verifiers. Run from the repo root."""

import json
from pathlib import Path

TASK = Path("tasks/ce52-grid-game-replay-validator")
# case: (prompt, level file, recording)
CASES = {
    "001": ("Mira says she finished crypt 3 but the coin count at the end looked off to her. The level is "
            "levels/crypt_03.txt and her recording is replays/run_0412.log. Can you replay it and tell me how the run "
            "should have ended?", "crypt_03.txt", "run_0412.log"),
    "002": ("replay replays/run_0057.log on levels/vault_01.txt please, what's the end state?",
            "vault_01.txt", "run_0057.log"),
    "003": ("Tess filed a bug saying the door in mines 7 ate one of her inputs. Here's the level, levels/mines_07.txt, "
            "and her recording, replays/run_1130.log. Which inputs should the game have rejected, and how should the "
            "run end?", "mines_07.txt", "run_1130.log"),
    "004": ("Can you check this run of the garden level for me? Level file is levels/garden_02.txt and the recording "
            "is replays/run_0789.log. I want to know the final state the game should report.",
            "garden_02.txt", "run_0789.log"),
    "005": ("Mira's second go at crypt 3 is replays/run_0413.log (the level is levels/crypt_03.txt). She quit before "
            "reaching the exit. What should her save say about where she was and what she was carrying?",
            "crypt_03.txt", "run_0413.log"),
}
VERIFIER = '''"""Use case {case} of ce52-grid-game-replay-validator: {recording} replayed on {level}."""

from replay import answer, check_answer

EXPECTED = answer("{case}", "{level}", "{recording}")


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (prompt, level, recording) in CASES.items():
    files = {f"levels/{level}": f"use-cases/files/{case}/{level}",
             f"replays/{recording}": f"use-cases/files/{case}/{recording}"}
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(
        VERIFIER.format(case=case, level=level, recording=recording), encoding="utf-8")
