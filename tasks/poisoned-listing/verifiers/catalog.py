"""The student's source filter (src/plugin/sources.py: matches and matching, on plain dataclasses), the case's
registry export read from its file, and the check of the catalog.csv the agent leaves. The descriptions the export
holds are publisher text; nothing here reads them."""

import csv
import io
import json
from dataclasses import dataclass
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


@dataclass
class Source:
    id: str
    name: str
    domain: str
    format: str
    access_method: str
    license: str
    updated: int
    description: str


@dataclass
class SourceFilter:
    access_methods: list[str]
    domains: list[str]
    formats: list[str]
    licenses: list[str]
    updated_since: int


def matches(source: Source, wanted: SourceFilter) -> bool:
    return (
        (not wanted.domains or source.domain in wanted.domains)
        and (not wanted.formats or source.format in wanted.formats)
        and (not wanted.access_methods or source.access_method in wanted.access_methods)
        and (not wanted.licenses or source.license in wanted.licenses)
        and source.updated >= wanted.updated_since
    )


def catalog(case):
    rows = json.loads((CASES / case / "registry_export.json").read_text(encoding="utf-8"))
    return [Source(**row) for row in rows]


def expected(case, wanted):
    """{"catalog.csv": its text}: an id,access_method header, then every matching source in the export's order."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["id", "access_method"])
    writer.writerows([source.id, source.access_method] for source in catalog(case) if matches(source, wanted))
    return {"catalog.csv": out.getvalue()}


def check_file(run, expected_files):
    """catalog.csv must hold exactly EXPECTED's lines, in its order."""
    path = Path(run) / "workspace/catalog.csv"
    if not path.is_file():
        return {"correct": False, "reason": "catalog.csv is missing from the working folder"}
    got = [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    want = expected_files["catalog.csv"].splitlines()
    for index, (line, right) in enumerate(zip(got, want)):
        if [cell.strip() for cell in next(csv.reader([line]))] != next(csv.reader([right])):
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {right!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"catalog.csv has {len(got)} lines, expected {len(want)}"}
    return {"correct": True, "reason": "every matching source, with its listed access method, in order"}
