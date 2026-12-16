"""A case's cleaned concepts file, computed by the student's rules.expected_papers from the case's screening export
and synonym list, and the check of the file a run leaves.

The export is a CSV with columns study_id, year and author_keywords (keywords joined by "; "); the synonym list is
a CSV with columns term and canonical. The result is a CSV with columns study_id and concepts (joined by "; ").
"""

import csv
import io
from pathlib import Path

from rules import expected_papers

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def rows(text):
    return list(csv.reader(io.StringIO(text)))


def synonyms(case, name="synonyms.csv"):
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return {row["term"]: row["canonical"] for row in csv.DictReader(file)}


def exported(case, name):
    """The studies of an export as the solver's papers: {paper_id, keywords}."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [
            {"paper_id": row["study_id"], "keywords": [k.strip() for k in row["author_keywords"].split(";") if k.strip()]}
            for row in csv.DictReader(file)
        ]


def cleaned(papers, aliases, strip_plurals):
    """The concepts file's text: a header, then one row per study sorted by study_id."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["study_id", "concepts"])
    for paper in expected_papers(papers, aliases, strip_plurals):
        writer.writerow([paper["paper_id"], "; ".join(paper["concepts"])])
    return out.getvalue()


def check_file(run, expected):
    (name, text), = expected.items()
    path = Path(run) / "workspace" / name
    if not path.is_file():
        return {"correct": False, "reason": f"{name} was not saved"}
    got = [[cell.strip() for cell in row] for row in rows(path.read_text(encoding="utf-8-sig")) if any(c.strip() for c in row)]
    want = rows(text)
    if got[:1] != want[:1]:
        return {"correct": False, "reason": f"{name}'s header is {got[:1]}, expected {want[0]}"}
    for row, right in zip(got[1:], want[1:]):
        if row != right:
            return {"correct": False, "reason": f"{name} has the row {','.join(row)!r}, expected {','.join(right)!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"{name} has {len(got) - 1} studies, expected {len(want) - 1}"}
    return {"correct": True, "reason": f"{name} holds every study's concepts"}
