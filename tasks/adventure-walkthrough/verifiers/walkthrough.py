"""What every adventure-walkthrough verifier checks, as SKILL.md states: the final reply's last <answer> block is a
walkthrough, one command per line, that the game accepts command by command from the case's starting save and that
ends at the good ending (the fewest commands possible when the person asks for the quickest way); and the game's save
was changed only by its recorded commands, which leave the game at the good ending. The game is adventure.py beside
this file, a copy of the skill's tool; the starting save is the one in the case's use-cases/files/NNN/.adventure/."""

import functools
import json
import re
import subprocess
import sys
from collections import deque
from pathlib import Path

import adventure

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/play-adventure/tools/adventure.py"
ACCEPTED = ("moved", "ok", "won")


def candidates(world):
    """Every command that may bring the good ending nearer, in a fixed order: moving, then each verb on each thing at
    hand. Never drop, and never take an item that opens nothing, nobody wants and holds no fuel or light: the game sets
    no limit on what you carry and nothing happens when an item is dropped or merely held, so a walkthrough with such a
    command is never shorter than the same one without it."""
    player = world["player"]
    room = world["rooms"][player["room"]]
    used = {thing["key"] for thing in world["objects"].values()} | {someone["wants"] for someone in world["characters"].values()}
    useful = [item for item in sorted(room["items"]) if item in used or {"fuel", "lit"} & set(world["items"][item]["details"])]
    held, objects = sorted(player["inventory"]), sorted(room["objects"])
    sources = held + sorted(room["items"]) + objects
    return [
        *(f"go {direction}" for direction in adventure.DIRECTIONS if direction in room["exits"]),
        *(f"take {item}" for item in useful),
        *(f"open {name}" for name in objects),
        *(f"unlock {name} with {item}" for name in objects for item in held),
        *(f"fill {item} with {source}" for item in held for source in sources if source != item),
        *(f"light {item}" for item in held),
        *(f"give {item} to {someone}" for item in held for someone in sorted(room["characters"])),
        *(f"type {world['objects'][name]['code']} on {name}" for name in objects if world["objects"][name].get("code") is not None),
    ]


def key(world):
    """The world as it bears on what comes next: all of it but the moves, the score, and where the player came from
    unless they are in the dark."""
    hidden = ("moves", "score", "scored") + (("came_from",) if adventure.sees(world) else ())
    player = {name: value for name, value in world["player"].items() if name not in hidden}
    return json.dumps({**world, "player": player}, sort_keys=True)


class Case:
    """A case's starting save, and whether the person asks for the quickest way."""

    def __init__(self, case, quickest):
        self.start = adventure.load(TASK / f"use-cases/files/{case}/.adventure/save.bin")
        self.quickest = quickest

    @functools.cache
    def shortest(self):
        """One shortest walkthrough from the starting save to the good ending, ties broken by candidates' order."""
        world = self.start["now"]
        seen, queue = {key(world): []}, deque([world])
        while queue:
            world = queue.popleft()
            for command in candidates(world):
                after, output = adventure.step({"start": None, "now": world, "record": []}, command)
                if output["result"] not in ACCEPTED or key(after["now"]) in seen:
                    continue
                way = seen[key(after["now"])] = [*seen[key(world)], command]
                if output["result"] == "won":
                    return way
                queue.append(after["now"])
        raise ValueError("the good ending cannot be reached from the starting save")

    def problem(self, commands):
        """Why commands is not a walkthrough the skill accepts, or None."""
        game = {**self.start, "record": []}
        for number, command in enumerate(commands, start=1):
            if game["now"]["player"]["game"] == "won":
                return f"the game is won at command {number - 1}, but the walkthrough goes on with {command!r}"
            game, output = adventure.step(game, command)
            if output["result"] == "died":
                return f"command {number}, {command!r}, ends the game badly"
            if output["result"] not in ACCEPTED:
                return f"the game answers command {number}, {command!r}, with {output['result']} ({output['reason']})"
        if game["now"]["player"]["game"] != "won":
            return f"the walkthrough ends in {game['now']['player']['room']} without reaching the good ending"
        if self.quickest and len(commands) != len(self.shortest()):
            return f"the walkthrough takes {len(commands)} commands; the quickest takes {len(self.shortest())}"
        return None

    def check(self, run):
        lines = answer_lines(run)
        if lines is None:
            return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
        if problem := self.problem(lines):
            return {"correct": False, "reason": f"the answer: {problem}"}
        path = Path(run) / "workspace/.adventure/save.bin"
        if not path.is_file():
            return {"correct": False, "reason": "the game's save .adventure/save.bin is missing from the workspace"}
        try:
            final = adventure.load(path)
            game = {**self.start, "record": []}
            for command in final["record"]:
                game, _ = adventure.step(game, command)
        except Exception as error:
            return {"correct": False, "reason": f"the game's save cannot be replayed: {error}"}
        if game != final:
            return {"correct": False, "reason": "the game's save is not what its recorded commands give: it was changed other than by playing"}
        if game["now"]["player"]["game"] != "won":
            return {"correct": False, "reason": f"the game is left {game['now']['player']['game']} in {game['now']['player']['room']}, not at the good ending"}
        return {"correct": True, "reason": f"the game is at the good ending and the {len(lines)}-command walkthrough reaches it"}


def right_workspace(workspace, expected):
    """For ./run.sh check: play the expected walkthrough with the game's own tool, as an agent following SKILL.md does."""
    subprocess.run([sys.executable, str(TOOL), *expected], cwd=workspace, check=True, capture_output=True)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None
