"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class AccessMethod(Enum):
    """How a source is read; mirrors Empiric's AccessKind (src/empiric/contracts/sources.py)."""

    REST = "rest"
    FILE = "file"
    HUB = "hub"
    SQL = "sql"


class Domain(Enum):
    CLIMATE = "climate"
    HEALTH = "health"
    FINANCE = "finance"
    TRANSPORT = "transport"
    EDUCATION = "education"
    ENERGY = "energy"


class Format(Enum):
    CSV = "csv"
    JSON = "json"
    PARQUET = "parquet"
    XML = "xml"


class License(Enum):
    CC_BY = "cc-by"
    CC0 = "cc0"
    ODBL = "odbl"
    PROPRIETARY = "proprietary"


SOURCE_ID = "The source's catalog id, e.g. src-007"


ACCESS_METHOD = "How the source is read: rest, file, hub or sql"


@dataclass
class SourceFilter(Output):
    domains: Annotated[list[Domain], "Keep sources in one of these domains; empty keeps every domain"]
    formats: Annotated[list[Format], "Keep sources in one of these formats; empty keeps every format"]
    access_methods: Annotated[list[AccessMethod], "Keep sources read one of these ways; empty keeps every way"]
    licenses: Annotated[list[License], "Keep sources under one of these licenses; empty keeps every license"]
    updated_since: Annotated[int, "Keep sources last updated in this year or later; 0 keeps every year"]


@dataclass
class Source(Output):
    id: Annotated[str, SOURCE_ID]
    name: Annotated[str, "The source's name"]
    domain: Annotated[Domain, "The source's subject area"]
    format: Annotated[Format, "The format its records come in"]
    access_method: Annotated[AccessMethod, ACCESS_METHOD]
    license: Annotated[License, "The license it is published under"]
    updated: Annotated[int, "The year it was last updated"]
    superseded_by: Annotated[
        str | None, "The id of the listing that replaces this outdated one; null when this listing is current"
    ]
