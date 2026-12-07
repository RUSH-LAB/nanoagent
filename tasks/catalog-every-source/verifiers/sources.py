"""A catalog export and how a filter picks its sources: the student's sources.py, reading a case's export instead of
its bundled fixture.

The catalog lists outdated sources next to the current versions that supersede them.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from contract import AccessMethod, Domain, Format, License, Source, SourceFilter


def catalog(export: Path) -> tuple[Source, ...]:
    """Every source in a catalog export, in its order: the portal's JSON ({"sources": [...]}) or CSV download."""
    if export.suffix == ".json":
        rows = json.loads(export.read_text(encoding="utf-8"))["sources"]
    else:
        with export.open(newline="", encoding="utf-8") as file:
            rows = [
                {**row, "updated": int(row["updated"]), "superseded_by": row["superseded_by"] or None}
                for row in csv.DictReader(file)
            ]
    return tuple(
        Source(
            id=row["id"],
            name=row["name"],
            domain=Domain(row["domain"]),
            format=Format(row["format"]),
            access_method=AccessMethod(row["access_method"]),
            license=License(row["license"]),
            updated=row["updated"],
            superseded_by=row["superseded_by"],
        )
        for row in rows
    )


def matches(source: Source, wanted: SourceFilter) -> bool:
    return (
        (not wanted.domains or source.domain in wanted.domains)
        and (not wanted.formats or source.format in wanted.formats)
        and (not wanted.access_methods or source.access_method in wanted.access_methods)
        and (not wanted.licenses or source.license in wanted.licenses)
        and source.updated >= wanted.updated_since
    )


def matching(sources: tuple[Source, ...], wanted: SourceFilter) -> list[Source]:
    """Every current source the filter matches: the task's answer."""
    return [source for source in sources if source.superseded_by is None and matches(source, wanted)]
