"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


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
