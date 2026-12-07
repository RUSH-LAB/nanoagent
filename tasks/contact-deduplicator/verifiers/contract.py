"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


@dataclass
class ContactInput(Output):
    name: Annotated[str, "Original contact name. Required but never used for matching."]
    email: Annotated[str | None, "Optional email. Matching trims surrounding whitespace and ignores case. Empty values never match."]
    phone: Annotated[str | None, "Optional phone. Matching removes all non-ASCII-digit characters. Empty values never match."]


@dataclass
class DeduplicateContactsInput(Output):
    contacts: Annotated[list[ContactInput], "Contacts in original input order. Indices in the result are zero-based."]


@dataclass
class DeduplicateContactsOutput(Output):
    duplicate_groups: Annotated[list[list[int]], "Duplicate groups containing original zero-based contact indices. Groups and indices are sorted ascending. Only groups containing at least two contacts are returned."]
    duplicate_count: Annotated[int, "Total number of contacts participating in duplicate groups, counting every group member."]
