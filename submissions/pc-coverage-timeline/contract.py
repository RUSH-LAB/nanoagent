"""Typed source records and complete coverage resolutions; declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    RESOLVE_COVERAGE = "resolve_coverage"


class Task(Enum):
    RESOLVE_COVERAGE = "resolve-coverage"
    RESOLVE_COVERAGE_LOCAL = "resolve-coverage-local"


class Category(Enum):
    HEALTH = "health"
    AUTO = "auto"


class TermField(Enum):
    DEDUCTIBLE = "deductible_cents"
    COINSURANCE = "coinsurance_bps"
    LIMIT = "limit_cents"


class ResolutionStatus(Enum):
    SELECTED = "selected"
    MISSING = "missing"
    OVERLAP = "overlap"
    ENDORSEMENT_CONFLICT = "endorsement_conflict"


@dataclass
class Terms(Output):
    deductible_cents: Annotated[int, "Nonnegative deductible in integer cents, at most 10^12"]
    coinsurance_bps: Annotated[int, "Patient coinsurance in basis points from 0 through 10000"]
    limit_cents: Annotated[int, "Nonnegative simulated per-claim insurer cap, at most 10^12 cents"]


@dataclass
class PolicyVersion(Output):
    policy_id: Annotated[str, "Policy identifier"]
    version_id: Annotated[str, "Globally unique policy version identifier"]
    category: Annotated[Category, "Health or auto coverage category"]
    effective_from: Annotated[str, "Inclusive Gregorian ISO date YYYY-MM-DD"]
    effective_to: Annotated[str | None, "Exclusive ISO end date, or null for no end"]
    terms: Annotated[Terms, "Base terms for this version"]


@dataclass
class TermOverride(Output):
    field: Annotated[TermField, "Which term the endorsement replaces"]
    value: Annotated[int, "Replacement integer amount or basis point rate"]


@dataclass
class Endorsement(Output):
    endorsement_id: Annotated[str, "Globally unique endorsement identifier"]
    policy_id: Annotated[str, "Policy identifier to which the endorsement applies"]
    category: Annotated[Category, "Coverage category to which it applies"]
    effective_from: Annotated[str, "Inclusive Gregorian ISO date"]
    effective_to: Annotated[str | None, "Exclusive ISO end date or null"]
    overrides: Annotated[list[TermOverride], "One to three distinct fields replaced by this endorsement"]


@dataclass
class ClaimEvent(Output):
    claim_id: Annotated[str, "Globally unique claim identifier"]
    policy_id: Annotated[str, "Policy identifier claimed against"]
    category: Annotated[Category, "Requested coverage category"]
    event_date: Annotated[str, "Gregorian ISO date of the insured event"]


@dataclass
class CoverageInput(Output):
    policies: Annotated[list[PolicyVersion], "At most 1000 base policy versions; overlapping versions are allowed"]
    endorsements: Annotated[list[Endorsement], "At most 1000 dated endorsements; conflicting values remain unresolved"]
    claims: Annotated[list[ClaimEvent], "At most 1000 claim events to resolve independently"]


@dataclass
class ClaimCoverageOutput(Output):
    claim_id: Annotated[str, "Original claim identifier"]
    status: Annotated[ResolutionStatus, "Selected, no matching version, overlap, or conflicting endorsements"]
    candidate_version_ids: Annotated[list[str], "All active matching base versions, sorted by ID"]
    version_id: Annotated[str | None, "The unique base version ID, otherwise null"]
    endorsement_ids: Annotated[list[str], "Sorted active matching endorsement IDs, only when the base is unique"]
    conflicting_fields: Annotated[list[TermField], "Sorted fields with different simultaneous active override values"]
    terms: Annotated[Terms | None, "Resolved terms only for selected results, otherwise null"]


@dataclass
class CoverageOutput(Output):
    resolutions: Annotated[list[ClaimCoverageOutput], "Exactly one complete resolution per input claim; order does not matter"]


TOOLS = {Tool.RESOLVE_COVERAGE: (CoverageInput, CoverageOutput)}
TASKS = {Task.RESOLVE_COVERAGE: (CoverageInput, CoverageOutput), Task.RESOLVE_COVERAGE_LOCAL: (CoverageInput, CoverageOutput)}
