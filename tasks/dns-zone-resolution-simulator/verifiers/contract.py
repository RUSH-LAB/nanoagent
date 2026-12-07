"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class RecordType(Enum):
    A = "A"
    AAAA = "AAAA"
    CNAME = "CNAME"


class QueryType(Enum):
    A = "A"
    AAAA = "AAAA"


class ResolutionStatus(Enum):
    ANSWER = "ANSWER"
    NXDOMAIN = "NXDOMAIN"
    NODATA = "NODATA"
    CNAME_LOOP = "CNAME_LOOP"


@dataclass
class DNSRecord:
    name: Annotated[str, "Lowercase absolute owner name ending in a dot."]
    record_type: Annotated[RecordType, "DNS record type."]
    value: Annotated[str, "IP address or lowercase absolute CNAME target."]
    ttl: Annotated[int, "Non-negative time-to-live in seconds."]


@dataclass
class DNSQuery:
    name: Annotated[str, "Lowercase absolute name ending in a dot."]
    query_type: Annotated[QueryType, "Address record type to resolve."]


@dataclass
class DNSZoneInput:
    origin: Annotated[str, "Lowercase absolute zone origin ending in a dot."]
    records: Annotated[list[DNSRecord], "Authoritative records contained in the zone."]
    queries: Annotated[list[DNSQuery], "One or more address queries in requested output order."]


@dataclass
class ResolutionStep:
    name: Annotated[str, "Owner name examined during resolution."]
    record_type: Annotated[RecordType, "Record type followed or returned."]
    values: Annotated[list[str], "Canonical ordered values in the selected RRset."]
    ttl: Annotated[int, "Shared TTL for the selected RRset."]


@dataclass
class ResolutionResult:
    query_name: Annotated[str, "Query name copied exactly from the task."]
    query_type: Annotated[QueryType, "Query type copied exactly from the task."]
    status: Annotated[ResolutionStatus, "Deterministic resolution outcome."]
    canonical_name: Annotated[
        str,
        "Final name examined, including a repeated name when a CNAME loop is detected.",
    ]
    answers: Annotated[
        list[DNSRecord],
        "Canonical ordered terminal A or AAAA records; empty unless status is ANSWER.",
    ]
    steps: Annotated[
        list[ResolutionStep],
        "CNAME RRsets followed and the terminal address RRset when present.",
    ]
