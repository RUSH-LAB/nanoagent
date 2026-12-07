"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class PaperKind(Enum):
    PMID = "pmid"
    DOI = "doi"
    TITLE = "title"


@dataclass
class Paper(Output):
    kind: Annotated[PaperKind, "Whether value is a PMID, a DOI, or an article title"]
    value: Annotated[str, "The PMID, DOI, or article title"]


@dataclass
class FullTextInput(Output):
    papers: Annotated[list[Paper], "Papers to check, in caller order, at most 20"]


@dataclass
class FullTextOutput(Output):
    available: Annotated[
        list[Paper],
        "Input papers whose PubMed record is in the free full text subset, in input order, duplicates removed",
    ]
