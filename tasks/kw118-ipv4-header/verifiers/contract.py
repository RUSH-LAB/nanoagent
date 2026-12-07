"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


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
