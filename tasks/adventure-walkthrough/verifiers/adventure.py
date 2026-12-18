"""The person's text adventure, driven from the command line: `python adventure.py "<command>" ["<command>" ...]` plays
each command in order and prints one JSON object per command, separated by a blank line. Run it from the folder that
holds the game's save, .adventure/save.bin, which holds the game's world as it stood when the save was handed over,
the world now, and every command played."""

import copy
import json
import sys
import zlib
from pathlib import Path

SAVE = Path(".adventure/save.bin")
DIRECTIONS = ["north", "south", "east", "west", "up", "down", "in", "out"]
SHORT = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
HELP = ["go <direction>", "n", "s", "e", "w", "u", "d", "look", "inventory", "i", "examine <thing>", "take <item>", "drop <item>", "open <thing>",
        "unlock <thing> with <item>", "fill <item> with <item>", "light <item>", "give <item> to <someone>", "type <code> on <thing>", "restart", "help"]


def load(path=SAVE):
    """The save: {"start": the world when the save was handed over, "now": the world now, "record": every command
    played, in order}. A world is {"max_score", "rooms", "objects", "items", "characters", "player"}:
    rooms: id -> {"dark", "ending" (null, "won" or "died"), "points", "exits": direction -> {"to", "kind", "door"},
    "items": [item ids], "objects": [object ids], "characters": [character ids]};
    objects: id -> {"state" (null, "locked", "closed" or "open"), "key" (the item that unlocks it, or null), "details",
    "effects" (of opening it, or of typing its code), and optionally "code" (what typed on it sets off its effects)}; items: id -> {"details", "points"}; characters: id -> {"blocking" (a direction or null), "wants",
    "effects"}; player: {"room", "came_from", "inventory", "moves", "score", "scored", "game"}.
    An effect is {"object": id, "state": state}, {"room": id, "direction": direction, "exit": exit},
    {"room": id, "dark": bool} or {"room": id, "item": id}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(game, path=SAVE):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(game, sort_keys=True).encode()))


def thing(words):
    return "_".join(words)


def parse(command):
    """(verb, arguments) for a command, or None if the game does not know it."""
    words = command.lower().split()
    if not words:
        return None
    if len(words) == 1 and (words[0] in DIRECTIONS or words[0] in SHORT):
        return "go", [SHORT.get(words[0], words[0])]
    if words[0] == "go" and len(words) == 2 and (words[1] in DIRECTIONS or words[1] in SHORT):
        return "go", [SHORT.get(words[1], words[1])]
    if words in (["look"], ["l"]):
        return "look", []
    if words in (["inventory"], ["i"]):
        return "inventory", []
    if words in (["help"], ["restart"]):
        return words[0], []
    if words[0] in ("examine", "take", "drop", "open", "light") and len(words) > 1:
        return words[0], [thing(words[1:])]
    joiner = {"unlock": "with", "fill": "with", "give": "to", "type": "on"}.get(words[0])
    if joiner and joiner in words[2:-1]:
        at = words.index(joiner, 2)
        return words[0], [thing(words[1:at]), thing(words[at + 1:])]
    return None


def lit(world):
    return any(world["items"][item]["details"].get("lit") for item in world["player"]["inventory"])


def sees(world):
    """Whether the player can see the room they are in."""
    return not world["rooms"][world["player"]["room"]]["dark"] or lit(world)


def back(world):
    """The direction out of the dark room the player is in that leads back where they came from, or None."""
    exits = world["rooms"][world["player"]["room"]]["exits"]
    return next((direction for direction in DIRECTIONS if direction in exits and exits[direction]["to"] == world["player"]["came_from"]), None)


def exit_view(world, exit):
    return {"kind": exit["kind"], "state": world["objects"][exit["door"]]["state"] if exit.get("door") else "open"}


def room_view(world):
    player = world["player"]
    room = world["rooms"][player["room"]]
    if not sees(world):
        way = back(world)
        return {"id": None, "dark": True, "exits": {way: exit_view(world, room["exits"][way])} if way else {}}
    return {
        "id": player["room"],
        "dark": room["dark"],
        "exits": {direction: exit_view(world, room["exits"][direction]) for direction in DIRECTIONS if direction in room["exits"]},
        "objects": {name: {"state": world["objects"][name]["state"]} for name in sorted(room["objects"])},
        "items": sorted(room["items"]),
        "characters": {name: {"blocking": world["characters"][name]["blocking"]} for name in sorted(room["characters"])},
    }


def status(world):
    player = world["player"]
    return {"moves": player["moves"], "score": player["score"], "max_score": world["max_score"], "inventory": sorted(player["inventory"]), "game": player["game"]}


def score(world, name, points):
    player = world["player"]
    if points and name not in player["scored"]:
        player["scored"] = sorted([*player["scored"], name])
        player["score"] += points


def apply(world, effects):
    for effect in effects:
        if "object" in effect:
            world["objects"][effect["object"]]["state"] = effect["state"]
        elif "dark" in effect:
            world["rooms"][effect["room"]]["dark"] = effect["dark"]
        elif "item" in effect:
            world["rooms"][effect["room"]]["items"] = sorted([*world["rooms"][effect["room"]]["items"], effect["item"]])
        else:
            world["rooms"][effect["room"]]["exits"][effect["direction"]] = effect["exit"]


def go(world, direction):
    """(result, reason) of moving."""
    player = world["player"]
    room = world["rooms"][player["room"]]
    if not sees(world) and direction != back(world):
        player["game"] = "dead"
        return "died", "no_light"
    if direction not in room["exits"]:
        return "failed", "no_exit"
    exit = room["exits"][direction]
    state = exit_view(world, exit)["state"]
    if state != "open":
        return "failed", state
    if any(world["characters"][name]["blocking"] == direction for name in room["characters"]):
        return "failed", "blocked"
    player["came_from"], player["room"] = player["room"], exit["to"]
    arrived = world["rooms"][exit["to"]]
    score(world, exit["to"], arrived["points"])
    if arrived["ending"]:
        player["game"] = "won" if arrived["ending"] == "won" else "dead"
        return arrived["ending"], None
    return "moved", None


def act(world, verb, arguments):
    """(result, reason, details) of a command other than moving, looking or restarting."""
    player = world["player"]
    room = world["rooms"][player["room"]]
    held = player["inventory"]
    seen = sees(world)
    here = (room["items"] + room["objects"] + room["characters"]) if seen else []
    if verb == "inventory":
        return "ok", None, None
    if verb == "examine":
        name = arguments[0]
        if name in held or name in here:
            if name in world["items"]:
                return "ok", None, world["items"][name]["details"]
            if name in world["objects"]:
                return "ok", None, {"state": world["objects"][name]["state"], **world["objects"][name]["details"]}
            return "ok", None, {"blocking": world["characters"][name]["blocking"]}
        return "failed", "not_here" if seen else "no_light", None
    if verb == "take":
        name = arguments[0]
        if name in held:
            return "failed", "already_held", None
        if name not in here:
            return "failed", "not_here" if seen else "no_light", None
        if name not in room["items"]:
            return "failed", "cannot", None
        room["items"].remove(name)
        player["inventory"] = sorted([*held, name])
        score(world, name, world["items"][name]["points"])
        return "ok", None, None
    if verb == "drop":
        name = arguments[0]
        if name not in held:
            return "failed", "not_held", None
        held.remove(name)
        room["items"] = sorted([*room["items"], name])
        return "ok", None, None
    if verb in ("open", "unlock"):
        name = arguments[0]
        if name not in here:
            return "failed", "not_here" if seen else "no_light", None
        if name not in world["objects"] or world["objects"][name]["state"] is None:
            return "failed", "cannot", None
        door = world["objects"][name]
        if verb == "open":
            if door["state"] != "closed":
                return "failed", door["state"], None
            door["state"] = "open"
            apply(world, door["effects"])
            return "ok", None, None
        if arguments[1] not in held:
            return "failed", "not_held", None
        if door["state"] != "locked":
            return "failed", "not_locked", None
        if door["key"] != arguments[1]:
            return "failed", "wrong_item", None
        door["state"] = "closed"
        return "ok", None, None
    if verb == "fill":
        name, source = arguments
        if name not in held:
            return "failed", "not_held", None
        if source not in held and source not in here:
            return "failed", "not_here" if seen else "no_light", None
        target = world["items"][name]["details"]
        giver = (world["items"] if source in world["items"] else world["objects"]).get(source, {}).get("details", {})
        if "fuel" not in target or giver.get("fuel") != "full" or "lit" in giver:
            return "failed", "cannot", None
        if target["fuel"] == "full":
            return "failed", "already_full", None
        target["fuel"] = "full"
        if source in world["items"]:
            giver["fuel"] = "empty"
        return "ok", None, None
    if verb == "light":
        name = arguments[0]
        if name not in held:
            return "failed", "not_held", None
        details = world["items"][name]["details"]
        if "lit" not in details:
            return "failed", "cannot", None
        if details["lit"]:
            return "failed", "already_lit", None
        if details.get("fuel") == "empty":
            return "failed", "no_fuel", None
        details["lit"] = True
        return "ok", None, None
    if verb == "type":
        code, name = arguments
        if name not in here:
            return "failed", "not_here" if seen else "no_light", None
        if world["objects"].get(name, {}).get("code") is None:
            return "failed", "cannot", None
        if code != world["objects"][name]["code"]:
            return "failed", "wrong_code", None
        apply(world, world["objects"][name]["effects"])
        return "ok", None, None
    name, someone = arguments
    if name not in held:
        return "failed", "not_held", None
    if someone not in room["characters"] or not seen:
        return "failed", "not_here" if seen else "no_light", None
    character = world["characters"][someone]
    if character["wants"] != name:
        return "failed", "refused", None
    held.remove(name)
    room["characters"].remove(someone)
    apply(world, character["effects"])
    return "ok", None, None


def step(game, command):
    """The game after playing command, and what the game prints for it."""
    game = copy.deepcopy(game)
    game["record"].append(command)
    world = game["now"]
    before = room_view(world) if world["player"]["game"] == "playing" else None
    parsed = parse(command)
    details, shown = None, False
    if parsed is None:
        result, reason = "unknown_command", None
    elif parsed[0] == "restart":
        game["now"] = world = copy.deepcopy(game["start"])
        world["player"]["moves"] -= 1
        result, reason, shown = "ok", None, True
    elif parsed[0] == "help":
        result, reason, details = "ok", None, HELP
    elif world["player"]["game"] != "playing":
        result, reason = "failed", "game_over"
    elif parsed[0] == "look":
        result, reason, shown = "ok", None, True
    elif parsed[0] == "go":
        result, reason = go(world, parsed[1][0])
        shown = result in ("moved", "won")
    else:
        result, reason, details = act(world, *parsed)
    world["player"]["moves"] += 1
    after = room_view(world) if world["player"]["game"] == "playing" or result == "won" else None
    output = {"command": command, "result": result, "reason": reason}
    if details is not None:
        output["commands" if parsed[0] == "help" else "details"] = copy.deepcopy(details)
    output["room"] = after if shown or (after is not None and after != before) else None
    output["status"] = status(world)
    return game, output


def main(commands):
    if not commands:
        sys.exit('usage: python adventure.py "<command>" ["<command>" ...]')
    game = load()
    printed = []
    for command in commands:
        game, output = step(game, command)
        printed.append(json.dumps(output, indent=2))
    save(game)
    print("\n\n".join(printed))


if __name__ == "__main__":
    main(sys.argv[1:])
