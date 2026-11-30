from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    ALLOCATE_SUBNETS = "allocate_subnets"


class Task(Enum):
    ALLOCATE_IPV4_SUBNETS = "allocate-ipv4-subnets"


class Status(Enum):
    ALLOCATED = "allocated"
    INFEASIBLE = "infeasible"


@dataclass
class SubnetRequest(Output):
    id: Annotated[str, "Unique non-empty request id"]
    hosts: Annotated[int, "Required usable host addresses, 1 to 1000"]


@dataclass
class AllocateInput(Output):
    base_cidr: Annotated[str, "Canonical IPv4 network in CIDR notation, prefix /8 through /28"]
    requests: Annotated[list[SubnetRequest], "One to eight subnet requests"]


@dataclass
class Allocation(Output):
    id: Annotated[str, "Request id"]
    cidr: Annotated[str, "Allocated canonical subnet"]
    usable_hosts: Annotated[int, "Usable addresses in the allocated subnet"]


@dataclass
class AllocateOutput(Output):
    status: Annotated[Status, "Whether every request fits"]
    allocations: Annotated[list[Allocation], "Allocations sorted by request id, or empty if infeasible"]


TOOLS = {Tool.ALLOCATE_SUBNETS: (AllocateInput, AllocateOutput)}
TASKS = {Task.ALLOCATE_IPV4_SUBNETS: (AllocateInput, AllocateOutput)}
