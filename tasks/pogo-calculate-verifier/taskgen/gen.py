"""Builds tasks/pogo-calculate-verifier. Run from the worktree after save_facts.py: python3 gen.py

Copies the student's verifier/iv.py (its one relative import made plain) and the contract types it uses, writes the use
cases (each reaching only raw.githubusercontent.com, where the agent reads the pinned Game Master) and their verifiers,
and checks that every plausible mistake changes some case's answer."""

import importlib
import json
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/pogo-calculate-verifier"
OUT = Path.cwd() / "tasks/pogo-calculate-verifier"
# The catch each message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
CASES = {
    "001": (("MEWTWO", "raid", 2387), "Just caught a 2,387 CP Mewtwo from a regular raid. What are its IVs?"),
    "002": (("DRAGONITE", "wild", 2530, 27, 145, 2),
            "Caught a wild Dragonite today, 2530 CP and 145 HP. I'm trainer level 27 and the appraisal gave it two "
            "stars. What could its IVs be?"),
    "003": (("RAICHU_ALOLA", "weather-wild", 1839, 33, 118),
            "Just got an Alolan Raichu in the wild while the weather boost was on, CP 1839 with 118 HP. I'm level 33. "
            "Which IV spreads are possible?"),
    "004": (("LARVITAR", "egg", 509, 18, 84),
            "My Larvitar finally hatched: CP 509, HP 84. I picked the egg up back when I was level 18, I'm 19 now. "
            "Which IV combinations fit?"),
    "005": (("GIBLE", "research", 453, None, 83, 3),
            "Got a Gible from a field research task, CP 453 and 83 HP, and the appraisal shows three stars. What are "
            "its IVs?"),
}
VERIFIER = '''"""Use case {n} of pogo-calculate-verifier: {pokemon} from a {encounter} encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve{catch!r}


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
text = (SUB / "verifier/iv.py").read_text(encoding="utf-8")
assert text.count("from .game_master import") == 1
(OUT / "verifiers/iv.py").write_text(text.replace("from .game_master import", "from game_master import"),
                                     encoding="utf-8")
shutil.copy(HERE / "pogo.py", OUT / "verifiers/pogo.py")
subprocess.run([sys.executable, str(HERE.parents[1] / "defra-flight-policy/taskgen/trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers/contract.py"), "Encounter", "IVInput", "IVSpread"], check=True)
sys.path.insert(0, str(OUT / "verifiers"))
(OUT / "use-cases").mkdir(parents=True)
for n, (catch, prompt) in CASES.items():
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, pokemon=catch[0], encounter=catch[1], catch=catch), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "hosts": ["raw.githubusercontent.com"]},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)

# The plausible mistakes, each a changed reading of the catch; each must change some case's answer.
import game_master  # noqa: E402
import pogo  # noqa: E402
from contract import Encounter, IVInput  # noqa: E402

templates = {t["templateId"]: t["data"] for t in json.loads((HERE / "latest.json").read_text(encoding="utf-8"))}


def lines(catch):
    found = [f"{s.attack}/{s.defense}/{s.hp} at level {lv}" for s in pogo.candidates(catch) for lv in s.levels]
    return sorted(found or ["none"])


def mistaken(n, change):
    catch = CASES[n][0]
    base = IVInput(catch[0], Encounter(catch[1]), catch[2], *catch[3:], *[None] * (6 - len(catch)), None, None, None)
    return lines(change(base))


MISTAKES = {
    "the appraisal left out": lambda c: replace(c, stars=None),
    "max HP left out": lambda c: replace(c, hp=None),
    "a weather-boosted catch treated as a plain wild one": lambda c: replace(
        c, encounter=Encounter.WILD if c.encounter is Encounter.WEATHER_WILD else c.encounter),
    "an egg's level from the trainer level at hatching": lambda c: replace(
        c, trainer_level=c.trainer_level + 1 if c.encounter is Encounter.EGG else c.trainer_level),
    "the regular form's stats for a regional form": lambda c: replace(c, pokemon=c.pokemon.removesuffix("_ALOLA")),
}
for mistake, change in MISTAKES.items():
    caught = [n for n in CASES if mistaken(n, change) != sorted(importlib.import_module(f"verifier_{n}").EXPECTED)]
    print(f"{mistake}: {caught}")
    assert caught, mistake
assert game_master.STATS["RAICHU"] != game_master.STATS["RAICHU_ALOLA"]
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
