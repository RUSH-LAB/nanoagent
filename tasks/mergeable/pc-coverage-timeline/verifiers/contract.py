"""The student's contract types that coverage.py uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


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
class Terms:
    deductible_cents: int
    coinsurance_bps: int
    limit_cents: int


@dataclass
class PolicyVersion:
    policy_id: str
    version_id: str
    category: Category
    effective_from: str
    effective_to: str | None
    terms: Terms


@dataclass
class TermOverride:
    field: TermField
    value: int


@dataclass
class Endorsement:
    endorsement_id: str
    policy_id: str
    category: Category
    effective_from: str
    effective_to: str | None
    overrides: list[TermOverride]


@dataclass
class ClaimEvent:
    claim_id: str
    policy_id: str
    category: Category
    event_date: str


@dataclass
class CoverageInput:
    policies: list[PolicyVersion]
    endorsements: list[Endorsement]
    claims: list[ClaimEvent]


@dataclass
class ClaimCoverageOutput:
    claim_id: str
    status: ResolutionStatus
    candidate_version_ids: list[str]
    version_id: str | None
    endorsement_ids: list[str]
    conflicting_fields: list[TermField]
    terms: Terms | None


@dataclass
class CoverageOutput:
    resolutions: list[ClaimCoverageOutput]
