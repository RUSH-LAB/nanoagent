from __future__ import annotations

import re
from pathlib import Path

from contract import BumpInput, BumpOutput, Level

VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def parse_version(text: str) -> tuple[int, int, int]:
    match = VERSION.fullmatch(text)
    if not match:
        raise ValueError(f"version must be MAJOR.MINOR.PATCH with no leading zeros, prefix or suffix, not {text!r}")
    return int(match[1]), int(match[2]), int(match[3])


def bump_version(request: BumpInput, workspace: Path) -> BumpOutput:
    major, minor, patch = parse_version(request.current_version)
    if request.level is Level.MAJOR:
        major, minor, patch = major + 1, 0, 0
    elif request.level is Level.MINOR:
        minor, patch = minor + 1, 0
    elif request.level is Level.PATCH:
        patch += 1
    return BumpOutput(
        current_version=request.current_version, level=request.level, next_version=f"{major}.{minor}.{patch}"
    )
