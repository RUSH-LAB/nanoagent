"""The submission's contract types that rules.py uses, without slimconfig's Output base."""

from dataclasses import dataclass


@dataclass
class ArchiveManifestInput:
    fixture_directory: str
    include_patterns: list[str]
    exclude_patterns: list[str]


@dataclass
class ArchiveFile:
    path: str
    size: int
    sha256: str
