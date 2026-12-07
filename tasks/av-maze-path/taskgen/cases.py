"""Write av-maze-path's five use cases and verifiers. Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/av-maze-path"
CASES = {
    "001": ("level3.txt", "I'm making a little dungeon crawler and level 3's layout is in level3.txt. What's the shortest way from the spawn to the exit? I want to make sure it isn't too quick to run through."),
    "002": ("crypt.txt", "Playtesters say they can't finish the crypt level. Can you check crypt.txt and tell me if the exit is even reachable from the spawn?"),
    "003": ("sewers.txt", "fewest steps from spawn to exit in sewers.txt?"),
    "004": ("keep_level.txt", "Hey, could you look at keep_level.txt for me? I put a bunch of doors in this one and I'd like to know how long the fastest route from the start to the exit is now, and what it is."),
    "005": ("arena.txt", "For the speedrun par time on the arena map I need the minimum number of moves from spawn to exit, and the route itself. The map is arena.txt."),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of av-maze-path: the shortest route through {name}, any route of that length accepted."""

from route import check_route, expected

EXPECTED = expected("{case}", "{name}")


def check(run):
    return check_route(run, "{case}", "{name}", EXPECTED)
''',
        encoding="utf-8",
    )
