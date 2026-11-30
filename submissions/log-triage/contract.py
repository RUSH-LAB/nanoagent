"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    READ_LOG = "read_log"
    INCIDENT = "incident"


class Task(Enum):
    TRIAGE_LOG = "triage-log"


class Case(Enum):
    NIGHT_BATCH = "night-batch"
    API_GATEWAY = "api-gateway"
    REPORT_WORKER = "report-worker"
    EDGE_PROXY = "edge-proxy"


class Fault(Enum):
    DISK_FULL = "disk-full"
    AUTH_REJECTED = "auth-rejected"
    TIMEOUT = "timeout"
    BAD_CONFIG = "bad-config"
    RATE_LIMITED = "rate-limited"
    OUT_OF_MEMORY = "out-of-memory"


CASE = "Which incident's log to look at"
LINES = "The log, one line per entry, in the order they were written"
FAULT = (
    "What actually went wrong. disk-full: a write failed because the volume is full."
    " auth-rejected: credentials were refused. timeout: something waited and gave up, and nothing"
    " else explains why. bad-config: the service was given a configuration it could not accept."
    " rate-limited: a quota or request limit was reached. out-of-memory: the process grew past"
    " what it was allowed and was stopped."
)
EVIDENCE = "The one log line that shows the fault, copied exactly as read_log returned it"


@dataclass
class CaseInput(Output):
    case: Annotated[Case, CASE]


@dataclass
class LogOutput(Output):
    case: Annotated[Case, "The incident the log belongs to"]
    lines: Annotated[list[str], LINES]
    count: Annotated[int, "How many lines the log holds"]


@dataclass
class TriageOutput(Output):
    case: Annotated[Case, "The incident triaged, as the task gave it"]
    fault: Annotated[Fault, FAULT]
    evidence: Annotated[str, EVIDENCE]


@dataclass
class IncidentOutput(Output):
    case: Annotated[Case, "The incident this describes"]
    lines: Annotated[list[str], LINES]
    fault: Annotated[Fault, FAULT]
    evidence: Annotated[list[str], "Every log line that shows the fault; any one of them will do"]


TOOLS = {
    Tool.READ_LOG: (CaseInput, LogOutput),
    Tool.INCIDENT: (CaseInput, IncidentOutput),
}
TASKS = {
    Task.TRIAGE_LOG: (CaseInput, TriageOutput),
}
