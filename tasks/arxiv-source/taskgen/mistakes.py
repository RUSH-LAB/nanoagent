"""Checks that no arxiv-source case is degenerate: each plausible mistake makes the verifier reject at least one
case's run. Downloads each source once from arXiv. Run from tasks/arxiv-source/verifiers."""

import importlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import source  # noqa: E402
from arxiv import fetch  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
ROOT = Path(tempfile.mkdtemp())
ARCHIVES = {}


def run(case, answer, build):
    """A made-up run of ``case``: its final reply names ``answer``, and ``build(workspace)`` leaves its files."""
    folder = ROOT / f"{case}-{len(list(ROOT.iterdir()))}"
    (folder / "workspace").mkdir(parents=True)
    reply = f"Done.\n<answer>\narXiv: {answer}\n</answer>"
    (folder / "transcript.json").write_text(json.dumps({"entries": [{"type": "assistant_message", "content": reply}]}))
    build(folder / "workspace")
    return MODULES[case].check(folder)["correct"]


def right(case):
    return lambda workspace: shutil.copytree(ROOT / "right" / case, workspace / source.FACTS[case]["folder"])


def moved(case, folder):
    return lambda workspace: shutil.copytree(ROOT / "right" / case, workspace / folder)


def archive_only(case):
    def build(workspace):
        (workspace / source.FACTS[case]["folder"]).mkdir(parents=True)
        (workspace / source.FACTS[case]["folder"] / "source.tar.gz").write_bytes(ARCHIVES[case])
    return build


def archive_beside(case):
    def build(workspace):
        right(case)(workspace)
        (workspace / source.FACTS[case]["folder"] / "source.tar.gz").write_bytes(ARCHIVES[case])
    return build


def renamed_main(case):
    def build(workspace):
        right(case)(workspace)
        folder = workspace / source.FACTS[case]["folder"]
        if (folder / "main.tex").exists():
            (folder / "main.tex").rename(folder / "paper.tex")
    return build


for case in CASES:
    ARCHIVES[case] = fetch(f"https://export.arxiv.org/src/{source.FACTS[case]['arxiv_id']}", limit=source.MAX_DOWNLOAD)
    target = ROOT / "right" / case
    target.mkdir(parents=True)
    source.unpack_source(ARCHIVES[case], target)
    assert run(case, source.FACTS[case]["arxiv_id"], right(case)), case


def mistake(name, make):
    """``make(case)`` gives (answer, build) for the mistaken run, or None where the mistake cannot happen."""
    rejected = [case for case in CASES if make(case) and not run(case, *make(case))]
    print(f"{name}: rejected in {rejected or 'NOTHING'}")
    return bool(rejected)


ID = {case: source.FACTS[case]["arxiv_id"] for case in CASES}
results = [
    mistake("the search's first result taken for the GAN paper",
            lambda c: ("1502.02761", right(c)) if c == "004" else None),
    mistake("the version kept in the id", lambda c: (ID[c] + "v9", right(c)) if c == "002" else None),
    mistake("the version kept in the folder name",
            lambda c: (ID[c], moved(c, source.FACTS[c]["folder"] + "v9")) if c == "002" else None),
    mistake("an old-style id's slash kept as a folder",
            lambda c: (ID[c], moved(c, "refs/" + ID[c])) if "/" in ID[c] else None),
    mistake("the archive saved but not unpacked", lambda c: (ID[c], archive_only(c))),
    mistake("the archive left beside the unpacked files", lambda c: (ID[c], archive_beside(c))),
    mistake("a single-file source saved under another name", lambda c: (ID[c], renamed_main(c))),
    mistake("saved in the working folder instead of the one asked for",
            lambda c: (ID[c], moved(c, source.FACTS[c]["folder"].split("/", 1)[1]))),
]
shutil.rmtree(ROOT)
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
