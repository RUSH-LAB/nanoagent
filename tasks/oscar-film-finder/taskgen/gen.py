"""Builds tasks/oscar-film-finder. Run from the worktree after save_facts.py: python3 gen.py

Copies the student's verifier/checks.py (its one relative import made plain) and the contract types it uses, writes the
use cases (each reaching only raw.githubusercontent.com, where the agent reads the pinned oscars.csv) and their
verifiers, checks the saved facts against the student's own data.py, and checks that every plausible mistake changes
some case's answer, rebuilding the nominations from the saved raw file under each mistake."""

import csv
import gzip
import importlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/oscar-film-finder"
OUT = Path.cwd() / "tasks/oscar-film-finder"
CASES = json.loads((HERE / "cases.json").read_text())["cases"]
VERIFIER = '''"""Use case {n} of oscar-film-finder: films of {first} to {last} that {said}."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve({first}, {last}, {won!r}, {not_won!r}, {nominated_not_won!r})


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
text = (SUB / "verifier/checks.py").read_text(encoding="utf-8")
assert text.count("from .data import") == 1
(OUT / "verifiers/checks.py").write_text(text.replace("from .data import", "from data import"), encoding="utf-8")
shutil.copy(HERE / "oscar.py", OUT / "verifiers/oscar.py")
subprocess.run([sys.executable, str(HERE.parents[1] / "defra-flight-policy/taskgen/trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers/contract.py"), "Award", "Status"], check=True)
sys.path.insert(0, str(OUT / "verifiers"))

# The saved facts are the student's own data for those years.
spec = importlib.util.spec_from_file_location("student_data", SUB / "verifier/data.py")
student = importlib.util.module_from_spec(spec)
spec.loader.exec_module(student)
import data  # noqa: E402

assert all(data.CEREMONIES[year] == student.CEREMONIES[year] for year in data.CEREMONIES)

for n, case in CASES.items():
    folder = OUT / "use-cases"
    folder.mkdir(parents=True, exist_ok=True)
    said = "; ".join(f"{label} {', '.join(case[field])}" for label, field in (
        ("won", "won"), ("did not win", "not_won"), ("were nominated for but lost", "nominated_not_won")) if case[field])
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, first=case["first_year"], last=case["last_year"], said=said, won=case["won"], not_won=case["not_won"],
        nominated_not_won=case["nominated_not_won"]), encoding="utf-8")
    (folder / f"{n}.json").write_text(json.dumps({
        "prompt": case["prompt"], "verifier": f"verifiers/verifier_{n}.py", "hosts": ["raw.githubusercontent.com"]},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)

# The plausible mistakes, each a different reading of the raw file; each must change some case's answer.
spec = importlib.util.spec_from_file_location("build_data", SUB / "tests/build_data.py")
build_data = importlib.util.module_from_spec(spec)
sys.modules["build_data"] = build_data
spec.loader.exec_module(build_data)
RAW = list(csv.DictReader(io.StringIO(gzip.decompress((HERE / "oscars.csv.gz").read_bytes()).decode("utf-8")),
                          delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\"))


def standings(merge_colour=True, every_film=True, ceremony_year=False):
    award_of = {c: a for a, cs in build_data.AWARDS.items() for c in cs if merge_colour or "(" not in c
                or a == "directing" or c.startswith("WRITING") or c.startswith("DOCUMENTARY") or c.startswith("MUSIC")}
    found = {}
    for row in RAW:
        written = row["Year"]
        year = int(written[:4]) + (1 if "/" in written else 0)
        if ceremony_year:
            year = int(row["Ceremony"]) + 1928
        award = award_of.get(row["CanonicalCategory"])
        if not award or not row["Film"] or row["Category"] in build_data.HONORARY:
            continue
        titles = row["Film"].split("|")
        for title in titles if every_film else titles[:1]:
            awards = found.setdefault(year, {}).setdefault(build_data.folded(title), (title, {}))[1]
            awards[award] = awards.get(award, False) or row["Winner"] == "True"
    return found


def answer(table, case, nominated_for_not_won=False):
    films = []
    for year in range(case["first_year"], case["last_year"] + 1):
        for title, awards in table.get(year, {}).values():
            ok = all(awards.get(a) for a in case["won"])
            ok &= all((a in awards if nominated_for_not_won else True) and not awards.get(a) for a in case["not_won"])
            ok &= all(a in awards and not awards[a] for a in case["nominated_not_won"])
            if ok:
                films.append((build_data.folded(title), year))
    return sorted(films)


RIGHT = standings()
MISTAKES = {
    "a film not nominated counted as not having lost": lambda c: answer(RIGHT, c, nominated_for_not_won=True),
    "the ceremony's year taken for the film year": lambda c: answer(standings(ceremony_year=True), c),
    "black-and-white and color awards kept apart": lambda c: answer(standings(merge_colour=False), c),
    "a nomination naming several films counted for the first only": lambda c: answer(standings(every_film=False), c),
}
from checks import expected  # noqa: E402
from contract import Award  # noqa: E402

for n, case in CASES.items():  # the raw reading agrees with the student's
    films = expected(case["first_year"], case["last_year"], *([Award(a) for a in case[f]]
                                                             for f in ("won", "not_won", "nominated_not_won")))[2]
    assert answer(RIGHT, case) == sorted((build_data.folded(t), y) for t, y in films), n
for mistake, wrong in MISTAKES.items():
    caught = [n for n, case in CASES.items() if wrong(case) != answer(RIGHT, case)]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
