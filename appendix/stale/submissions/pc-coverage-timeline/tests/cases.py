"""Small, synthetic, hand-computed instances; no generated run logs live here."""

from copy import deepcopy

BASE = {
    "policies": [
        {"policy_id": "P", "version_id": "v1", "category": "health", "effective_from": "2026-01-01",
         "effective_to": "2026-07-01", "terms": {"deductible_cents": 10000, "coinsurance_bps": 2000, "limit_cents": 100000}},
        {"policy_id": "P", "version_id": "v2", "category": "health", "effective_from": "2026-07-01",
         "effective_to": None, "terms": {"deductible_cents": 20000, "coinsurance_bps": 1500, "limit_cents": 200000}},
    ],
    "endorsements": [
        {"endorsement_id": "e1", "policy_id": "P", "category": "health", "effective_from": "2026-06-01",
         "effective_to": "2026-08-01", "overrides": [{"field": "deductible_cents", "value": 5000}]},
        {"endorsement_id": "e2", "policy_id": "P", "category": "health", "effective_from": "2026-07-01",
         "effective_to": None, "overrides": [{"field": "limit_cents", "value": 120000}]},
    ],
    "claims": [
        {"claim_id": "before", "policy_id": "P", "category": "health", "event_date": "2026-06-30"},
        {"claim_id": "boundary", "policy_id": "P", "category": "health", "event_date": "2026-07-01"},
        {"claim_id": "missing", "policy_id": "Q", "category": "health", "event_date": "2026-07-01"},
    ],
}
EXPECTED = {"resolutions": [
    {"claim_id": "before", "status": "selected", "candidate_version_ids": ["v1"], "version_id": "v1",
     "endorsement_ids": ["e1"], "conflicting_fields": [],
     "terms": {"deductible_cents": 5000, "coinsurance_bps": 2000, "limit_cents": 100000}},
    {"claim_id": "boundary", "status": "selected", "candidate_version_ids": ["v2"], "version_id": "v2",
     "endorsement_ids": ["e1", "e2"], "conflicting_fields": [],
     "terms": {"deductible_cents": 5000, "coinsurance_bps": 1500, "limit_cents": 120000}},
    {"claim_id": "missing", "status": "missing", "candidate_version_ids": [], "version_id": None,
     "endorsement_ids": [], "conflicting_fields": [], "terms": None},
]}

CONFLICT = deepcopy(BASE)
CONFLICT["claims"] = [deepcopy(BASE["claims"][1])]
CONFLICT["endorsements"].append({
    "endorsement_id": "e3", "policy_id": "P", "category": "health", "effective_from": "2026-07-01",
    "effective_to": None, "overrides": [{"field": "deductible_cents", "value": 6000}],
})
CONFLICT_EXPECTED = {"resolutions": [{
    "claim_id": "boundary", "status": "endorsement_conflict", "candidate_version_ids": ["v2"], "version_id": "v2",
    "endorsement_ids": ["e1", "e2", "e3"], "conflicting_fields": ["deductible_cents"], "terms": None,
}]}

OVERLAP = deepcopy(BASE)
OVERLAP["claims"] = [deepcopy(BASE["claims"][1])]
duplicate = deepcopy(BASE["policies"][1])
duplicate["version_id"] = "v3"
OVERLAP["policies"].append(duplicate)
OVERLAP_EXPECTED = {"resolutions": [{
    "claim_id": "boundary", "status": "overlap", "candidate_version_ids": ["v2", "v3"], "version_id": None,
    "endorsement_ids": [], "conflicting_fields": [], "terms": None,
}]}

CASES = [
    {"label": "version-transition-and-no-coverage", "arguments": BASE, "expected": EXPECTED},
    {"label": "contradictory-active-endorsements", "arguments": CONFLICT, "expected": CONFLICT_EXPECTED},
    {"label": "overlapping-base-versions", "arguments": OVERLAP, "expected": OVERLAP_EXPECTED},
]
