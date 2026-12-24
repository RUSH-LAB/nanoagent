"""Independent Gregorian/interval/override audit, importing neither tools nor a model."""

import re
from collections import defaultdict
from dataclasses import asdict

from contract import Category, ResolutionStatus, TermField

from .checks import result


def valid_date(value):
    if not isinstance(value, str) or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) is None:
        return False
    year, month, day = [int(part) for part in value.split("-")]
    if year < 1 or not 1 <= month <= 12:
        return False
    leap = year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)
    lengths = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= day <= lengths[month - 1]


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}", value) is not None


def bounded(value, maximum=10**12):
    return type(value) is int and 0 <= value <= maximum


def verify_input(value):
    if any(len(rows) > 1000 for rows in [value.policies, value.endorsements, value.claims]):
        return result(False, "each collection is limited to 1000 records")
    for rows, ids in [
        (value.policies, [p.version_id for p in value.policies]),
        (value.endorsements, [e.endorsement_id for e in value.endorsements]),
        (value.claims, [c.claim_id for c in value.claims]),
    ]:
        if len(set(ids)) != len(ids) or not all(valid_id(identifier) for identifier in ids):
            return result(False, "record identifiers are invalid or repeated")
        if not all(valid_id(row.policy_id) and row.category in list(Category) for row in rows):
            return result(False, "policy IDs or categories are invalid")
    for row in value.policies + value.endorsements:
        if not valid_date(row.effective_from):
            return result(False, "invalid interval start")
        if row.effective_to is not None and (not valid_date(row.effective_to) or row.effective_to <= row.effective_from):
            return result(False, "interval end must be valid and strictly later")
    for policy in value.policies:
        if not all([bounded(policy.terms.deductible_cents), bounded(policy.terms.limit_cents),
                    bounded(policy.terms.coinsurance_bps, 10000)]):
            return result(False, "invalid base terms")
    for endorsement in value.endorsements:
        fields = [change.field for change in endorsement.overrides]
        if not 1 <= len(fields) <= 3 or len(set(fields)) != len(fields):
            return result(False, "override fields must be nonempty and distinct")
        for change in endorsement.overrides:
            if change.field not in list(TermField):
                return result(False, "unrecognized override field")
            if not bounded(change.value, 10000 if change.field == TermField.COINSURANCE else 10**12):
                return result(False, "invalid override value")
    if not all(valid_date(claim.event_date) for claim in value.claims):
        return result(False, "invalid event date")
    return result(True, "source records are valid")


def covers(record, claim):
    # Valid canonical ISO strings have the same ordering as Gregorian dates.
    return record.policy_id == claim.policy_id and record.category == claim.category and (
        record.effective_from <= claim.event_date and (
            record.effective_to is None or claim.event_date < record.effective_to
        )
    )


def verify_output(given, made, workspace):
    source_check = verify_input(given)
    if not source_check["valid"]:
        return source_check
    rows = made.resolutions
    expected_ids = {claim.claim_id for claim in given.claims}
    if len(rows) != len(expected_ids) or {row.claim_id for row in rows} != expected_ids:
        return result(False, "result must contain each input claim exactly once")
    actual = {row.claim_id: row for row in rows}
    for claim in given.claims:
        row = actual[claim.claim_id]
        versions = [policy for policy in given.policies if covers(policy, claim)]
        candidates = sorted(policy.version_id for policy in versions)
        if row.candidate_version_ids != candidates:
            return result(False, "active base candidate IDs differ", claim_id=claim.claim_id)
        if len(versions) != 1:
            status = ResolutionStatus.MISSING if len(versions) == 0 else ResolutionStatus.OVERLAP
            if row.status != status or row.version_id is not None or row.endorsement_ids or row.conflicting_fields or row.terms is not None:
                return result(False, "missing or overlapping base versions must remain unresolved", claim_id=claim.claim_id)
            continue
        base = versions[0]
        active = [endorsement for endorsement in given.endorsements if covers(endorsement, claim)]
        if row.version_id != base.version_id or row.endorsement_ids != sorted(e.endorsement_id for e in active):
            return result(False, "selected base or active endorsement IDs differ", claim_id=claim.claim_id)
        values = defaultdict(list)
        for endorsement in active:
            for change in endorsement.overrides:
                values[change.field].append(change.value)
        conflicts = sorted([key for key, entries in values.items() if any(entry != entries[0] for entry in entries)],
                           key=lambda key: key.value)
        if conflicts:
            if row.status != ResolutionStatus.ENDORSEMENT_CONFLICT or row.conflicting_fields != conflicts or row.terms is not None:
                return result(False, "conflicting simultaneous overrides must remain unresolved", claim_id=claim.claim_id)
        else:
            desired = asdict(base.terms)
            for key, entries in values.items():
                desired[key.value] = entries[0]
            if row.status != ResolutionStatus.SELECTED or row.conflicting_fields or row.terms is None:
                return result(False, "unique conflict-free coverage must be selected", claim_id=claim.claim_id)
            observed = asdict(row.terms)
            if any(type(amount) is not int for amount in observed.values()) or observed != desired:
                return result(False, "resolved terms do not follow base terms and active overrides", claim_id=claim.claim_id)
    return result(True, "every coverage resolution matches the independent temporal audit", claims=len(rows))


def verify_task(arguments, output, reference, workspace):
    return verify_output(arguments, output, workspace)
