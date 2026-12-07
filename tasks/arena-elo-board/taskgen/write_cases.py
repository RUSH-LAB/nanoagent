"""Writes arena-elo-board's use-cases/NNN.json and verifiers/verifier_NNN.py: python write_cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/arena-elo-board"

CASES = {
    "001": (
        "votes.csv",
        "a clean week of votes at the default rating and K.",
        '"001/votes.csv"',
        "Can you turn this week's arena votes into a leaderboard? The export is attached.",
    ),
    "002": (
        "small_models_votes.csv",
        "ties and ties (bothbad), on a board the person says starts at 1200 with K 24.",
        '"002/small_models_votes.csv", initial_rating=1200.0, k_factor=24.0',
        "This is the export from our second arena, the one for the small models. That board seeds new models at "
        "1200 and uses a K of 24 rather than our usual settings. Could you work out the standings?",
    ),
    "003": (
        "arena_export.csv",
        "rows to skip: self-play, rows with no vote, and battles voted twice.",
        '"003/arena_export.csv"',
        "Here's yesterday's arena export. What does the leaderboard look like?",
    ),
    "004": (
        "all_votes.csv",
        "two servers' exports joined, so out of time order, on a board at 1500 with K 16.",
        '"004/all_votes.csv", initial_rating=1500.0, k_factor=16.0',
        "We ran Friday's arena session on two servers, so I pasted the second server's export under the first "
        "one's and saved it as all_votes.csv. It's for the main board, where everyone starts at 1500 and K is 16. "
        "Who came out on top, and how does everyone else rank?",
    ),
    "005": (
        "pilot_votes.csv",
        "equal ratings, placed by name with no shared places.",
        '"005/pilot_votes.csv"',
        "only a handful of votes came in during the pilot, but my boss wants to see a leaderboard anyway. "
        "export attached, can you make one?",
    ),
}

VERIFIER = '''"""Use case {n} of arena-elo-board: {what}"""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard({args})


def check(run):
    return check_leaderboard(run, EXPECTED)
'''

for n, (name, what, args, prompt) in CASES.items():
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, what=what, args=args), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {name: f"use-cases/files/{n}/{name}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
print("written")
