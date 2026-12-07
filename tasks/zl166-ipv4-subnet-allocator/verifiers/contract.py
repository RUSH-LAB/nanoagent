"""The student's contract.py types that allocate_subnets uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    ALLOCATED = "allocated"
    INFEASIBLE = "infeasible"


@dataclass
class SubnetRequest:
    id: str
    hosts: int


@dataclass
class AllocateInput:
    base_cidr: str
    requests: list[SubnetRequest]


@dataclass
class Allocation:
    id: str
    cidr: str
    usable_hosts: int


@dataclass
class AllocateOutput:
    status: Status
    allocations: list[Allocation]
