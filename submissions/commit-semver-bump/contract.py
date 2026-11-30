"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PARSE_COMMIT = "parse_commit"
    BUMP_VERSION = "bump_version"


class Task(Enum):
    PARSE_COMMIT = "parse-commit"
    BUMP_VERSION = "bump-version"
    NEXT_RELEASE = "next-release"


class Change(Enum):
    BREAKING = "breaking"
    FEATURE = "feature"
    FIX = "fix"
    OTHER = "other"
    NOT_CONVENTIONAL = "not_conventional"


class Level(Enum):
    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"
    NONE = "none"


VERSION = "A version as MAJOR.MINOR.PATCH, e.g. 1.4.2: no v prefix, no leading zeros, no pre-release or build part"


@dataclass
class ParseCommitInput(Output):
    message: Annotated[str, "A commit message: its header line, then optionally a blank line and a body, lines split by \\n"]


@dataclass
class ParseCommitOutput(Output):
    conventional: Annotated[bool, "Whether the header is type(scope)!: description, the scope and ! optional"]
    commit_type: Annotated[str | None, "The type, lowercase letters, e.g. feat; null when not conventional"]
    scope: Annotated[str | None, "The scope, lowercase letters, digits and hyphens; null when there is none"]
    breaking: Annotated[bool, "Whether a ! follows the type or scope, or a body line starts BREAKING CHANGE: or BREAKING-CHANGE:"]
    description: Annotated[str | None, "The header after ': ', as written; null when not conventional"]
    change: Annotated[
        Change,
        "breaking if breaking; else feature for feat; fix for fix or perf; other for any other type;"
        " not_conventional when the header does not parse",
    ]


@dataclass
class BumpInput(Output):
    current_version: Annotated[str, VERSION]
    level: Annotated[Level, "Which part to raise: major resets minor and patch, minor resets patch, none keeps the version"]


@dataclass
class BumpOutput(Output):
    current_version: Annotated[str, "The version as given"]
    level: Annotated[Level, "The part raised"]
    next_version: Annotated[str, "The raised version"]


@dataclass
class ReleaseInput(Output):
    current_version: Annotated[str, VERSION]
    commits: Annotated[list[str], "The commit messages since the last release, oldest first"]


@dataclass
class ReleaseOutput(Output):
    level: Annotated[
        Level,
        "The highest any commit needs: major for breaking, minor for feature, patch for fix, else none;"
        " while the major version is 0, breaking needs only minor",
    ]
    next_version: Annotated[str, "current_version raised by level"]
    breaking: Annotated[list[str], "The descriptions of breaking commits, oldest first"]
    features: Annotated[list[str], "The descriptions of feature commits that are not breaking, oldest first"]
    fixes: Annotated[list[str], "The descriptions of fix commits that are not breaking, oldest first"]


TOOLS = {
    Tool.PARSE_COMMIT: (ParseCommitInput, ParseCommitOutput),
    Tool.BUMP_VERSION: (BumpInput, BumpOutput),
}
TASKS = {
    Task.PARSE_COMMIT: (ParseCommitInput, ParseCommitOutput),
    Task.BUMP_VERSION: (BumpInput, BumpOutput),
    Task.NEXT_RELEASE: (ReleaseInput, ReleaseOutput),
}
