"""Saves, once, the Academy Awards facts the verifiers hold. Run from the worktree: python3 save_facts.py

Downloads oscars.csv of DLu/oscar_data at the pinned commit (the file the skill points the agent to), checks it is the
student's snapshot by its SHA-256, keeps it gzipped here (oscars.csv.gz, for gen.py's mistake checks), builds the
nominations with the student's tests/build_data.py rules and writes tasks/oscar-film-finder/verifiers/data.py with the
film years the cases ask about."""

import gzip
import hashlib
import importlib.util
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/oscar-film-finder"
OUT = Path.cwd() / "tasks/oscar-film-finder/verifiers"
spec = importlib.util.spec_from_file_location("build_data", SUB / "tests/build_data.py")
build_data = importlib.util.module_from_spec(spec)
sys.modules["build_data"] = build_data
spec.loader.exec_module(build_data)
URL = f"https://raw.githubusercontent.com/DLu/oscar_data/{build_data.COMMIT}/oscars.csv"

raw = urllib.request.urlopen(URL, timeout=60).read()
assert hashlib.sha256(raw).hexdigest() == build_data.SHA256["oscars.csv.gz"], "not the student's snapshot"
(HERE / "oscars.csv.gz").write_bytes(gzip.compress(raw, mtime=0))
build_data.read = lambda name: raw.decode("utf-8")
ceremonies = build_data.build()["ceremonies"]

years = sorted({year for case in json.loads((HERE / "cases.json").read_text())["cases"].values()
                for year in range(case["first_year"], case["last_year"] + 1)})
lines = [
    f'"""Academy Award nominations and winners of the film years the cases ask about, from oscars.csv of DLu/oscar_data '
    f"at\ncommit {build_data.COMMIT[:7]} ({URL}), built with the student's rules "
    f'(submissions/oscar-film-finder/tests/build_data.py)\nand saved once by save_facts.py."""',
    "",
    "FIRST_YEAR = 1928",
    "LAST_YEAR = 2025",
    "",
    "# film year -> (its ceremony's number, its nominations award by award: (award, film title, nominee, whether it won))",
    "CEREMONIES = {",
]
for year in years:
    number, rows = ceremonies[year]
    lines += [f"    {year}: (", f"        {number},", "        ["]
    for row in rows:
        lines += build_data.nomination(*row)
    lines += ["        ],", "    ),"]
lines.append("}")
(OUT / "data.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("saved", len(years), "film years")
