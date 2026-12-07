"""Builds tasks/vc-report-generator. Run from the worktree: python3 gen.py

Each case attaches the student's 40-company snapshot of the YC Startup Directory (src/plugin/data/companies.json) as
the analyst's directory export, companies.csv (the same export as vc-query-evaluator), and asks for the facts of a
screening memo on one company as of a year: its competitors in the export, its risk score and the recommendation. An
attached export is fixed, so its answer does not change though the live directory does. The student's competitors()
and verifier/rules.py score() give every answer. Then checks every plausible mistake changes some case's answer."""

import csv
import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/vc-report-generator"
OUT = Path.cwd() / "tasks/vc-report-generator"
EXPORT = "use-cases/files/001/companies.csv"
DATA = json.loads((SUB / "src/plugin/data/companies.json").read_text(encoding="utf-8"))

# case -> (company, as of year, prompt)
CASES = {
    "001": ("Amplitude", 2026,
            "I'm drafting a screening memo on Amplitude. From the attached YC export, who are its competitors, and "
            "what risk score and recommendation does our rubric give it as of 2026?"),
    "002": ("Instacart", 2014,
            "For a retro on deals we looked at in 2014: what would our screening rubric have said about Instacart "
            "back then? Use the YC company export I attached. I need the competitors, the risk score and the "
            "recommendation as of 2014."),
    "003": ("Twitch", 2026,
            "Partner asked for a quick screen on Twitch as of 2026. Competitors from the attached export, "
            "risk score and recommendation please."),
    "004": ("Benchling", 2026,
            "Can you run Benchling through our screening rubric as of 2026? The YC export is attached. Who does it "
            "compete with in there, and what's the score and recommendation?"),
    "005": ("Bird", 2017,
            "Looking back at Bird, the Amsterdam messaging company, as of 2017. Using the attached YC directory "
            "export, list its competitors and give me the rubric's risk score and recommendation for that year."),
}
VERIFIER = '''"""Use case {n} of vc-report-generator: {name} as of {year}."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("{name}", {year})


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
(OUT / EXPORT).parent.mkdir(parents=True)
with open(OUT / EXPORT, "w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["Name", "Batch", "Location", "Industries", "Tagline"])
    writer.writerows([c["name"], c["batch"], c["location"], "; ".join(c["industries"]), c["tagline"].strip()]
                     for c in DATA)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
shutil.copy(HERE / "memo.py", OUT / "verifiers/memo.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (name, year, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in prompt, (n, bad)
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, name=name, year=year), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"companies.csv": EXPORT}},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)

import memo  # noqa: E402


# The plausible mistakes; each must change some case's answer.
def answer(name, year, rivals_of=None, cap=15, bonus=10, extra_year=0):
    every = memo.directory()
    company = every[name]
    rivals = rivals_of(company, every) if rivals_of else memo.competitors(company)
    years = year - int(company["batch"].split()[-1]) + extra_year
    hundredths = 30 + 10 * min(len(rivals), 4) - 2 * min(years, cap) + (0 if memo.tags(company)[1] else bonus)
    hundredths = max(0, min(100, hundredths))
    word = "invest" if hundredths < 35 else "further diligence" if hundredths < 55 else "pass"
    return ["Competitors: " + (", ".join(rivals) or "none"), f"Risk score: {hundredths / 100:.2f}",
            f"Recommendation: {word}"]


MISTAKES = {
    "competitors by the main industry": dict(rivals_of=lambda c, every: sorted(
        o["name"] for o in every.values() if o is not c and o["industries"][0] == c["industries"][0])),
    "the years since the batch not capped at 15": dict(cap=10_000),
    "no points for a missing sub-industry": dict(bonus=0),
    "the batch year counted as a year": dict(extra_year=1),
}
for n, (name, year, _) in CASES.items():
    assert answer(name, year) == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, settings in MISTAKES.items():
    caught = [n for n, (name, year, _) in CASES.items()
              if answer(name, year, **settings) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
