"""Temporal coverage selection. The verifier implements its own interval reasoning."""

import re
from datetime import date
from pathlib import Path

from contract import (
    Category,
    ClaimCoverageOutput,
    CoverageInput,
    CoverageOutput,
    ResolutionStatus,
    TermField,
    Terms,
)


def _date(value):
    if not isinstance(value, str) or re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is None:
        raise ValueError("dates must be YYYY-MM-DD")
    return date.fromisoformat(value)


def _identifier(value):
    if not isinstance(value, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}", value) is None:
        raise ValueError("identifiers must be 1..64 ASCII identifier characters")


def _integer(value, maximum=10**12):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError("amount/rate is outside its integer range")


def _validate(value):
    for records, key in [(value.policies, "version_id"), (value.endorsements, "endorsement_id"), (value.claims, "claim_id")]:
        if len(records) > 1000:
            raise ValueError("at most 1000 records in each collection")
        seen = set()
        for record in records:
            identifier = getattr(record, key)
            _identifier(identifier)
            if identifier in seen:
                raise ValueError("duplicate record identifier")
            seen.add(identifier)
            _identifier(record.policy_id)
            if not isinstance(record.category, Category):
                raise TypeError("unknown category")
    for record in [*value.policies, *value.endorsements]:
        start = _date(record.effective_from)
        if record.effective_to is not None and _date(record.effective_to) <= start:
            raise ValueError("date intervals must have a strictly later exclusive end")
    for policy in value.policies:
        _integer(policy.terms.deductible_cents)
        _integer(policy.terms.limit_cents)
        _integer(policy.terms.coinsurance_bps, 10000)
    for endorsement in value.endorsements:
        fields = [o.field for o in endorsement.overrides]
        if not 1 <= len(fields) <= 3 or len(set(fields)) != len(fields):
            raise ValueError("an endorsement must replace one to three distinct fields")
        for override in endorsement.overrides:
            if not isinstance(override.field, TermField):
                raise TypeError("unknown override field")
            _integer(override.value, 10000 if override.field == TermField.COINSURANCE else 10**12)
    for claim in value.claims:
        _date(claim.event_date)


def _active(record, event):
    event_date = _date(event.event_date)
    return (
        record.policy_id == event.policy_id and record.category == event.category
        and _date(record.effective_from) <= event_date
        and (record.effective_to is None or event_date < _date(record.effective_to))
    )


def resolve_coverage(value: CoverageInput, workspace: Path) -> CoverageOutput:
    _validate(value)
    output = []
    for claim in value.claims:
        candidates = sorted((p for p in value.policies if _active(p, claim)), key=lambda p: p.version_id)
        candidate_ids = [p.version_id for p in candidates]
        if len(candidates) != 1:
            status = ResolutionStatus.MISSING if not candidates else ResolutionStatus.OVERLAP
            output.append(ClaimCoverageOutput(claim.claim_id, status, candidate_ids, None, [], [], None))
            continue
        base = candidates[0]
        endorsements = sorted((e for e in value.endorsements if _active(e, claim)), key=lambda e: e.endorsement_id)
        overrides = {}
        for endorsement in endorsements:
            for override in endorsement.overrides:
                overrides.setdefault(override.field, set()).add(override.value)
        conflicts = sorted((field for field, values in overrides.items() if len(values) > 1), key=lambda f: f.value)
        if conflicts:
            output.append(ClaimCoverageOutput(
                claim.claim_id, ResolutionStatus.ENDORSEMENT_CONFLICT, candidate_ids, base.version_id,
                [e.endorsement_id for e in endorsements], conflicts, None,
            ))
            continue
        terms = {
            TermField.DEDUCTIBLE: base.terms.deductible_cents,
            TermField.COINSURANCE: base.terms.coinsurance_bps,
            TermField.LIMIT: base.terms.limit_cents,
        }
        for field, values in overrides.items():
            terms[field] = next(iter(values))
        output.append(ClaimCoverageOutput(
            claim.claim_id, ResolutionStatus.SELECTED, candidate_ids, base.version_id,
            [e.endorsement_id for e in endorsements], [],
            Terms(terms[TermField.DEDUCTIBLE], terms[TermField.COINSURANCE], terms[TermField.LIMIT]),
        ))
    return CoverageOutput(output)
