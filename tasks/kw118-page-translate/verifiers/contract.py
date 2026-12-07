"""The student's contract types that logic.py uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


class Access(Enum):
    READ = "read"
    WRITE = "write"


class Status(Enum):
    OK = "ok"
    ADDRESS = "address_fault"
    PAGE = "page_fault"
    PROTECTION = "protection_fault"


@dataclass
class Entry:
    page: int
    resident: bool
    frame: int
    writable: bool


@dataclass
class Request:
    address: int
    access: Access


@dataclass
class ComputeInput:
    page_size: int
    virtual_pages: int
    frames: int
    entries: list[Entry]
    requests: list[Request]


@dataclass
class ComputeOutput:
    statuses: list[Status]
    physical: list[int]
