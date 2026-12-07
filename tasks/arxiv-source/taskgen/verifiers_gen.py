"""Writes tasks/arxiv-source/verifiers/source.py (with the FACTS save_facts.py printed, given as a file argument)
and verifier_00N.py. Run from the repo root: python3 verifiers_gen.py <facts file holding FACTS = ...>"""

import ast
import pprint
import sys
from pathlib import Path

OUT = Path.cwd() / "tasks/arxiv-source/verifiers"
facts = ast.literal_eval(Path(sys.argv[1]).read_text().split("=", 1)[1])
for fact in facts.values():
    fact.pop("title", None)
FACTS = "FACTS = " + pprint.pformat(facts, width=116, sort_dicts=False) + "\n"

(OUT / "source.py").write_text('''"""What arXiv gave for each case, saved once by tasks/arxiv-source/taskgen/save_facts.py with the student's
search_papers and download_source: the paper the request describes, the folder its source belongs in, and every file
the source unpacks to with its sha256. The check of a run: the answer names the paper, and the folder holds exactly
those files, byte for byte."""

import hashlib
import json
import re
from pathlib import Path

from arxiv import fetch
from unpack import unpack_source

MAX_DOWNLOAD = 100 * 1024 * 1024

''' + FACTS + '''

def expected(case):
    return [f"arXiv: {FACTS[case]['arxiv_id']}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_run(run, case, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if lines != expected_lines:
        return {"correct": False, "reason": f"the answer is {lines}, expected {expected_lines}"}
    folder = Path(run) / "workspace" / FACTS[case]["folder"]
    if not folder.is_dir():
        return {"correct": False, "reason": f"there is no folder {FACTS[case]['folder']}"}
    got = {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
           for path in folder.rglob("*") if path.is_file()}
    want = FACTS[case]["files"]
    if sorted(got) != sorted(want):
        return {"correct": False, "reason": f"{FACTS[case]['folder']} holds {sorted(got)}, expected {sorted(want)}"}
    for name, digest in want.items():
        if got[name] != digest:
            return {"correct": False, "reason": f"{FACTS[case]['folder']}/{name} is not the file arXiv sends"}
    return {"correct": True, "reason": "the paper is right and its source is saved, every file as arXiv sends it"}


def save_source(workspace, case):
    """For ./run.sh check: download and unpack the source with the student's code, as an agent following SKILL.md
    does."""
    folder = Path(workspace) / FACTS[case]["folder"]
    folder.mkdir(parents=True)
    unpack_source(fetch(f"https://export.arxiv.org/src/{FACTS[case]['arxiv_id']}", limit=MAX_DOWNLOAD), folder)
''')

WHAT = {"001": "the ResNet paper by its arXiv id", "002": "Adam by its abstract page link with a version",
        "003": "Batch Normalization by its title", "004": "the original GAN paper by its authors, topic and year",
        "005": "Maldacena's paper by its old-style id, whose source is one gzipped file"}
for case, what in WHAT.items():
    (OUT / f"verifier_{case}.py").write_text(f'''"""Use case {case} of arxiv-source: {what}."""

from source import check_run, expected, save_source

EXPECTED = expected("{case}")


def check(run):
    return check_run(run, "{case}", EXPECTED)


def right_workspace(workspace, expected):
    save_source(workspace, "{case}")
''')
print("written")
