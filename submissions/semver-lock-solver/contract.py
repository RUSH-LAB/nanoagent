"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_REGISTRY = "pin_registry"
    READ_REGISTRY = "read_registry"
    WRITE_LOCKFILE = "write_lockfile"


class Task(Enum):
    SOLVE_LOCKFILE = "solve-lockfile"


SEED = "The case number, 1 to 100000: the same number always gives the same registry"
PINS = "One chosen version per package"


@dataclass
class Requirement(Output):
    package: Annotated[str, "The package required"]
    constraint: Annotated[str, "The versions allowed: ^1.2.0, ~1.2.0 or =1.2.0"]


@dataclass
class Release(Output):
    package: Annotated[str, "The package"]
    version: Annotated[str, "Its version, major.minor.patch"]
    yanked: Annotated[bool, "Whether the release was withdrawn, so it may not be used"]
    depends: Annotated[list[Requirement], "What this release requires of other packages"]


@dataclass
class Pin(Output):
    package: Annotated[str, "The package"]
    version: Annotated[str, "The version chosen"]


@dataclass
class SolveInput(Output):
    seed: Annotated[int, SEED]


@dataclass
class RegistryOutput(Output):
    seed: Annotated[int, SEED]
    requirements: Annotated[list[Requirement], "What the project itself requires"]
    releases: Annotated[list[Release], "Every release of every package"]


@dataclass
class PinnedRegistryOutput(Output):
    # The answer key: the registry and a backtracking solver's answer, out of the agent's sight.
    seed: Annotated[int, SEED]
    requirements: Annotated[list[Requirement], "What the project itself requires"]
    releases: Annotated[list[Release], "Every release of every package"]
    pins: Annotated[list[Pin], PINS]


@dataclass
class WriteLockInput(Output):
    seed: Annotated[int, SEED]
    pins: Annotated[list[Pin], PINS]


@dataclass
class LockOutput(Output):
    seed: Annotated[int, SEED]
    path: Annotated[str, "The saved lockfile, relative to the plugin workspace"]
    pins: Annotated[list[Pin], PINS]


TOOLS = {
    Tool.PIN_REGISTRY: (SolveInput, PinnedRegistryOutput),
    Tool.READ_REGISTRY: (SolveInput, RegistryOutput),
    Tool.WRITE_LOCKFILE: (WriteLockInput, LockOutput),
}
TASKS = {Task.SOLVE_LOCKFILE: (SolveInput, LockOutput)}
