"""Typed deterministic provenance audit of explicitly structured synthetic pages."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    AUDIT_EVIDENCE = "audit_evidence"


class Task(Enum):
    AUDIT_EVIDENCE = "audit-evidence"
    AUDIT_EVIDENCE_LOCAL = "audit-evidence-local"


class EvidenceStatus(Enum):
    SUPPORTED = "supported"
    MISSING_DOCUMENT = "missing_document"
    MISSING_PAGE = "missing_page"
    MISSING_QUOTE = "missing_quote"
    QUOTE_MISMATCH = "quote_mismatch"
    MALFORMED_QUOTE = "malformed_quote"
    KEY_MISMATCH = "key_mismatch"
    VALUE_MISMATCH = "value_mismatch"
    SOURCE_CONFLICT = "source_conflict"


@dataclass
class Page(Output):
    page: Annotated[int, "Positive page number, unique within its document"]
    text: Annotated[str, "Synthetic text; field evidence uses exact whole lines key=value"]


@dataclass
class Document(Output):
    document_id: Annotated[str, "Unique nonempty ASCII identifier"]
    pages: Annotated[list[Page], "Zero to 100 original source pages"]


@dataclass
class Fact(Output):
    fact_id: Annotated[str, "Unique nonempty ASCII identifier"]
    document_id: Annotated[str, "Claimed source document, which may be absent"]
    page: Annotated[int, "Claimed positive source page number, which may be absent"]
    key: Annotated[str, "ASCII lowercase field key matching [a-z][a-z0-9_]{0,63}"]
    value: Annotated[str, "Claimed exact field value, without Unicode or whitespace normalization"]
    quote: Annotated[str, "Claimed complete source line, or empty if not supplied"]


@dataclass
class AuditInput(Output):
    documents: Annotated[list[Document], "Zero to 100 uniquely identified synthetic documents"]
    facts: Annotated[list[Fact], "Zero to 1000 uniquely identified claimed field facts"]


@dataclass
class Finding(Output):
    fact_id: Annotated[str, "The audited fact"]
    status: Annotated[EvidenceStatus, "First applicable failure under the documented priority, or supported"]
    observed_values: Annotated[list[str], "Distinct exact values for this fact key on the source page"]


@dataclass
class AuditOutput(Output):
    findings: Annotated[list[Finding], "Exactly one complete finding for every input fact"]
    supported_count: Annotated[int, "Number of supported facts"]
    rejected_count: Annotated[int, "Number of facts with a failing provenance check"]


TOOLS = {Tool.AUDIT_EVIDENCE: (AuditInput, AuditOutput)}
TASKS = {
    Task.AUDIT_EVIDENCE: (AuditInput, AuditOutput),
    Task.AUDIT_EVIDENCE_LOCAL: (AuditInput, AuditOutput),
}
