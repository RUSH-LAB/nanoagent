from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    COMPUTE = "inspect_ipv4"
    SAVE = "save_result"


class Task(Enum):
    RUN = "ipv4-header"


@dataclass
class ComputeInput(Output):
    packet_hex: Annotated[str, "packet hex"]


@dataclass
class ComputeOutput(Output):
    error: Annotated[str, "error"]
    version: Annotated[int, "version"]
    ihl: Annotated[int, "ihl"]
    total_length: Annotated[int, "total length"]
    identification: Annotated[int, "identification"]
    flags: Annotated[int, "flags"]
    fragment_offset: Annotated[int, "fragment offset"]
    ttl: Annotated[int, "ttl"]
    protocol: Annotated[int, "protocol"]
    source: Annotated[str, "source"]
    destination: Annotated[str, "destination"]
    checksum_valid: Annotated[bool, "checksum valid"]


@dataclass
class SaveInput(Output):
    result: Annotated[ComputeOutput, "result"]


@dataclass
class SaveOutput(Output):
    path: Annotated[str, "path"]
    result: Annotated[ComputeOutput, "result"]


TOOLS = {Tool.COMPUTE: (ComputeInput, ComputeOutput), Tool.SAVE: (SaveInput, SaveOutput)}
TASKS = {Task.RUN: (ComputeInput, SaveOutput)}
