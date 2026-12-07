"""Builds tasks/vc-yc-extractor. Run from the worktree: python3 gen.py

Each case attaches the student's saved YC Startup Directory page (the browser's "save page", 40 company cards) and asks
which companies match an industry, a batch season and a range of batch years. A saved page is fixed, so its answer does
not change though the live directory does. The student's src/plugin/directory.py, copied with its snapshot path pointed
at the attachment, and its contract types give every answer. Then checks every plausible mistake changes some case's
answer."""

import importlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/vc-yc-extractor"
OUT = Path.cwd() / "tasks/vc-yc-extractor"
PAGE = "use-cases/files/001/yc_directory.html"

# case -> (industry, season, first year, last year, prompt)
CASES = {
    "001": ("Fintech", "any", 2005, 2026,
            "I saved the YC company directory page in my browser, it's attached. Which of the companies on it are "
            "fintech companies?"),
    "002": ("B2B", "Summer", 2010, 2014,
            "From the YC directory page I saved, which B2B companies went through a summer batch between 2010 and "
            "2014? Include both of those years."),
    "003": ("Healthcare", "Winter", 2005, 2026,
            "Our healthcare partner wants to meet founders from YC winter batches. Using the attached directory page, "
            "which healthcare companies were in a winter batch?"),
    "004": ("Industrials", "any", 2014, 2016,
            "Quick one: in the attached saved YC directory, which industrials companies are from 2014 through 2016 "
            "batches?"),
    "005": ("Consumer", "any", 2014, 2016,
            "I'm building a list of consumer startups from YC's 2014, 2015 and 2016 batches. Here's the directory "
            "page I saved. Which companies qualify?"),
}
VERIFIER = '''"""Use case {n} of vc-yc-extractor: {industry}, {season} batches, {first} to {last}."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("{industry}", "{season}", {first}, {last})


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
(OUT / PAGE).parent.mkdir(parents=True)
shutil.copy(SUB / "src/plugin/data/yc_directory.html", OUT / PAGE)
shutil.copy(SUB / "src/plugin/directory.py", OUT / "verifiers/directory.py")
subprocess.run([sys.executable, str(HERE / "trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers/contract.py"), "Card", "Company", "ExtractInput", "ExtractOutput", "ReadInput",
                "ReadOutput", "Season", "SeasonFilter"], check=True)
shutil.copy(HERE / "extract.py", OUT / "verifiers/extract.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (industry, season, first, last, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in prompt, (n, bad)
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, industry=industry, season=season, first=first, last=last), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"yc_directory.html": PAGE}},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)

import directory  # noqa: E402

RECORDS = [directory.company(card) for card in directory.cards()]


# The plausible mistakes; each must change some case's answer.
def answer(industry, season, first, last, tag=lambda r, i: r.industry.casefold() == i.casefold(),
           years=lambda y, a, b: a <= y <= b, seasons=True):
    kept = [r.name for r in RECORDS if tag(r, industry) and years(r.year, first, last)
            and (not seasons or season == "any" or r.season.value == season)]
    return kept or ["none"]


MISTAKES = {
    "the industry matched anywhere in the tags": dict(
        tag=lambda r, i: i.casefold() in f"{r.industry} {r.sub_industry}".casefold()),
    "the year range read without its ends": dict(years=lambda y, a, b: a < y < b),
    "the season ignored": dict(seasons=False),
}
for n, spec in CASES.items():
    assert answer(*spec[:4]) == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, settings in MISTAKES.items():
    caught = [n for n, spec in CASES.items()
              if answer(*spec[:4], **settings) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
