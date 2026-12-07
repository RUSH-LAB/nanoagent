"""Saves, once, the Game Master facts the verifiers hold. Run from the worktree: python3 save_facts.py

Downloads the pinned PokeMiners Game Master (the file the skill points the agent to), keeps it here (latest.json, for
gen.py's mistake checks), reads the whole-level CP multipliers and the base stats of the species the cases and the
mistakes need, checks them against the student's verifier/game_master.py, and writes
tasks/pogo-calculate-verifier/verifiers/game_master.py with them."""

import importlib.util
import json
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/pogo-calculate-verifier"
OUT = Path.cwd() / "tasks/pogo-calculate-verifier/verifiers"
COMMIT = "8e227be44f288d34463e23bf04e9b564d3c16f79"
URL = f"https://raw.githubusercontent.com/PokeMiners/game_masters/{COMMIT}/latest/latest.json"
SPECIES = ["MEWTWO", "DRAGONITE", "RAICHU", "RAICHU_ALOLA", "LARVITAR", "GIBLE"]

raw = urllib.request.urlopen(URL, timeout=120).read()
(HERE / "latest.json").write_bytes(raw)
templates = {t["templateId"]: t["data"] for t in json.loads(raw)}
multipliers = tuple(templates["PLAYER_LEVEL_SETTINGS"]["playerLevel"]["cpMultiplier"][:35])
stats = {}
for data in templates.values():
    settings = data.get("pokemonSettings")
    if settings:
        name = settings.get("form") or settings["pokemonId"]
        if name in SPECIES:
            s = settings["stats"]
            stats[name] = (s["baseAttack"], s["baseDefense"], s["baseStamina"])

spec = importlib.util.spec_from_file_location("student_gm", SUB / "verifier/game_master.py")
student = importlib.util.module_from_spec(spec)
spec.loader.exec_module(student)
assert multipliers == student.MULTIPLIERS
assert sorted(stats) == sorted(SPECIES) and all(stats[name] == student.STATS[name] for name in SPECIES)

lines = [f'"""The PokeMiners Game Master at commit {COMMIT[:7]},', URL,
         "the CP multiplier of each whole Pokémon level from 1 to 35 and the base Attack, Defense and Stamina of the",
         'species the cases ask about, saved once by save_facts.py."""', "", "MULTIPLIERS = (", *(f"    {m}," for m in multipliers), ")", "", "STATS = {",
         *(f'    "{name}": {stats[name]},' for name in sorted(stats)), "}"]
(OUT / "game_master.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("saved", len(stats), "species")
