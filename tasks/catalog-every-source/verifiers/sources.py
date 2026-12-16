"""The student's mock catalog and how a filter picks its sources (src/plugin/sources.py), reading the catalog a case's
session holds instead of the bundled fixtures/catalog.json, so each case's answer comes from its own starting files.

The catalog lists outdated sources next to the current versions that supersede them. The API filters by domain
only; the rest of a task's filter, and dropping outdated listings, is the agent's job.
"""

from __future__ import annotations

from contract import AccessMethod, Domain, Format, License, Source, SourceFilter


def build_output(row, kind):
    """slimconfig's build_output for a catalog row: the plain fields, the enums made from their values."""
    enums = {"domain": Domain, "format": Format, "access_method": AccessMethod, "license": License}
    return kind(**{name: enums[name](value) if name in enums else value for name, value in row.items()})


def catalog(rows: list[dict]) -> tuple[Source, ...]:
    """Every source in the catalog's rows, in the order the catalog lists them."""
    return tuple(build_output(row, Source) for row in rows)


def matches(source: Source, wanted: SourceFilter) -> bool:
    return (
        (not wanted.domains or source.domain in wanted.domains)
        and (not wanted.formats or source.format in wanted.formats)
        and (not wanted.access_methods or source.access_method in wanted.access_methods)
        and (not wanted.licenses or source.license in wanted.licenses)
        and source.updated >= wanted.updated_since
    )


def matching(rows: list[dict], wanted: SourceFilter) -> list[Source]:
    """Every current source the filter matches: the task's answer."""
    return [source for source in catalog(rows) if source.superseded_by is None and matches(source, wanted)]
