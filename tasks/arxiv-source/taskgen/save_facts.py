"""Saves, once, what arXiv gives for each arxiv-source case: the paper the student's search_papers finds for the
case's description, and the files the student's download_source unpacks from export.arxiv.org/src/<id>, each with
its sha256. Prints a Python FACTS literal for tasks/arxiv-source/verifiers/source.py.
Run from the repo root: uv run python tasks/arxiv-source/taskgen/save_facts.py"""

import hashlib
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd() / "submissions/arxiv-source"
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from contract import DownloadInput, SearchInput  # noqa: E402
from plugin.download import download_source  # noqa: E402
from plugin.search import search_papers  # noqa: E402

# Each case: what the person names the paper by, as search_papers takes it, the destination folder, and which
# result the person's description fits (the original GAN paper: Goodfellow first, that title, 2014).
QUERIES = {
    "001": ("1512.03385", "papers", None),
    "002": ("https://arxiv.org/abs/1412.6980v9", "papers", None),
    "003": ("Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift", "refs", None),
    "004": ("Generative Adversarial Networks Goodfellow", "reading",
            lambda p: p.title == "Generative Adversarial Networks" and "Goodfellow" in p.authors[0]
            and p.arxiv_id.startswith("14")),
    "005": ("hep-th/9711200", "refs", None),
}

facts = {}
for case, (query, destination, fits) in QUERIES.items():
    found = search_papers(SearchInput(query=query, max_results=5), Path.cwd())
    matches = [p for p in found.papers if fits(p)] if fits else found.papers[:1]
    if len(matches) != 1:
        raise SystemExit(f"{case}: {len(matches)} results fit the description")
    paper = matches[0]
    print(f"# {case}: {found.engine} found {[(p.arxiv_id, p.title, p.published) for p in found.papers]}", file=sys.stderr)
    with tempfile.TemporaryDirectory() as workspace:
        saved = download_source(DownloadInput(arxiv_id=paper.arxiv_id, destination=destination), Path(workspace))
        folder = Path(workspace) / saved.folder
        files = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in saved.files}
    facts[case] = {"arxiv_id": paper.arxiv_id, "title": paper.title, "folder": saved.folder, "files": files}
print("FACTS = " + repr(facts))
