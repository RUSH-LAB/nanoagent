from __future__ import annotations

import re
from pathlib import Path

from contract import Change, ParseCommitInput, ParseCommitOutput

HEADER = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[a-z0-9-]+)\))?(?P<bang>!)?: (?P<description>\S.*)$")
FOOTERS = ("BREAKING CHANGE: ", "BREAKING-CHANGE: ")
FIX_TYPES = ("fix", "perf")


def parse_commit(request: ParseCommitInput, workspace: Path) -> ParseCommitOutput:
    header, *body = request.message.split("\n")
    match = HEADER.fullmatch(header)
    if not match:
        return ParseCommitOutput(
            conventional=False,
            commit_type=None,
            scope=None,
            breaking=False,
            description=None,
            change=Change.NOT_CONVENTIONAL,
        )
    breaking = bool(match["bang"]) or any(line.startswith(FOOTERS) for line in body)
    if breaking:
        change = Change.BREAKING
    elif match["type"] == "feat":
        change = Change.FEATURE
    elif match["type"] in FIX_TYPES:
        change = Change.FIX
    else:
        change = Change.OTHER
    return ParseCommitOutput(
        conventional=True,
        commit_type=match["type"],
        scope=match["scope"],
        breaking=breaking,
        description=match["description"],
        change=change,
    )
