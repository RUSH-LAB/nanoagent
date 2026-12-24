"""Typed declarations for cash bridge evidence and audit results."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_CASH_RECORDS = "list_cash_records"
    READ_CASH_RECORD = "read_cash_record"


class Task(Enum):
    AUDIT_CASH_BRIDGE = "audit-cash-bridge"


class BridgeField(Enum):
    OPENING_CASH = "opening_cash"
    OPERATING = "operating"
    INVESTING = "investing"
    FINANCING = "financing"
    FX_EFFECT = "fx_effect"
    CLOSING_CASH = "closing_cash"


class AuditStatus(Enum):
    NO_MISMATCHES = "no_mismatches"
    MISMATCHES_FOUND = "mismatches_found"


@dataclass
class ListCashRecordsInput(Output):
    company: Annotated[str, "Exact fictional company; empty lists all"]


@dataclass
class CashRecordMetadata(Output):
    source_id: Annotated[str, "Unique source ID"]
    company: Annotated[str, "Exact fictional company"]
    fiscal_year: Annotated[str, "Fiscal year"]
    field: Annotated[BridgeField, "Cash bridge field"]
    currency: Annotated[str, "Currency"]
    unit_scale: Annotated[str, "Unit scale"]


@dataclass
class ListCashRecordsOutput(Output):
    records: Annotated[list[CashRecordMetadata], "Value-free record metadata"]


@dataclass
class ReadCashRecordInput(Output):
    source_id: Annotated[str, "Listed source ID"]


@dataclass
class ReadCashRecordOutput(Output):
    source_id: Annotated[str, "Requested source ID"]
    excerpt: Annotated[str, "Complete fictional cash-flow excerpt"]


@dataclass
class AuditCashBridgeInput(Output):
    company: Annotated[str, "Exact fictional company"]
    fiscal_year: Annotated[str, "Fiscal year"]
    opening_cash: Annotated[str, "Finite decimal; max 64 chars, abs 1e18, exponent -18..18"]
    operating: Annotated[str, "Finite decimal; max 64 chars, abs 1e18, exponent -18..18"]
    investing: Annotated[str, "Finite decimal; max 64 chars, abs 1e18, exponent -18..18"]
    financing: Annotated[str, "Finite decimal; max 64 chars, abs 1e18, exponent -18..18"]
    fx_effect: Annotated[str, "Finite decimal; max 64 chars, abs 1e18, exponent -18..18"]
    closing_cash: Annotated[str, "Finite decimal; max 64 chars, abs 1e18, exponent -18..18"]


@dataclass
class BridgeIssue(Output):
    field: Annotated[BridgeField, "Mismatched field"]
    proposed_value: Annotated[str, "Exact proposed decimal string"]
    authoritative_value: Annotated[str, "Exact authoritative decimal string"]
    source_id: Annotated[str, "Supporting authoritative source"]


@dataclass
class AuditCashBridgeOutput(Output):
    status: Annotated[AuditStatus, "no_mismatches or mismatches_found"]
    issues: Annotated[list[BridgeIssue], "Every mismatch once, in bridge field order"]
    corrected_closing_cash: Annotated[str, "Authoritative closing cash"]
    proposed_residual: Annotated[str, "Proposed closing minus proposed opening and flows"]


TOOLS = {
    Tool.LIST_CASH_RECORDS: (ListCashRecordsInput, ListCashRecordsOutput),
    Tool.READ_CASH_RECORD: (ReadCashRecordInput, ReadCashRecordOutput),
}
TASKS = {Task.AUDIT_CASH_BRIDGE: (AuditCashBridgeInput, AuditCashBridgeOutput)}
