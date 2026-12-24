"""Manually calculated public synthetic examples, not runtime evidence."""


def event(event_id, amount, *, claim="a", date="2026-11-01", kind="payment", reverses=""):
    return {
        "event_id": event_id,
        "claim_id": claim,
        "posted_on": date,
        "kind": kind,
        "amount_cents": amount,
        "reverses_id": reverses,
    }


def balance(claim, expected, paid, included, excluded=(), duplicates=()):
    delta = expected - paid
    return {
        "claim_id": claim,
        "expected_cents": expected,
        "paid_cents": paid,
        "balance_cents": delta,
        "status": "balanced" if delta == 0 else ("underpaid" if delta > 0 else "overpaid"),
        "included_event_ids": list(included),
        "excluded_event_ids": list(excluded),
        "duplicate_event_ids": list(duplicates),
    }


CASES = [
    {
        "label": "duplicate-and-future",
        "arguments": {
            "as_of": "2026-11-02",
            "claims": [{"claim_id": "a", "expected_cents": 1000}, {"claim_id": "b", "expected_cents": 0}],
            "events": [event("p1", 300), event("p1", 300), event("p2", 200), event("p3", 100, date="2026-11-03")],
        },
        "expected": {"balances": [balance("a", 1000, 500, ["p1", "p2"], ["p3"], ["p1"]), balance("b", 0, 0, [])]},
    },
    {
        "label": "full-reversal",
        "arguments": {
            "as_of": "2026-11-02",
            "claims": [{"claim_id": "a", "expected_cents": 700}],
            "events": [event("r1", 700, kind="reversal", reverses="p1"), event("p1", 700, date="2026-10-30")],
        },
        "expected": {"balances": [balance("a", 700, 0, ["p1", "r1"])]},
    },
    {
        "label": "equal-amounts-distinct-ids",
        "arguments": {
            "as_of": "2026-11-02",
            "claims": [{"claim_id": "a", "expected_cents": 500}],
            "events": [
                event("p1", 300),
                event("p2", 300),
                event("r2", 300, date="2026-11-03", kind="reversal", reverses="p2"),
            ],
        },
        "expected": {"balances": [balance("a", 500, 600, ["p1", "p2"], ["r2"])]},
    },
    {
        "label": "empty-ledger",
        "arguments": {"as_of": "2026-02-28", "claims": [], "events": []},
        "expected": {"balances": []},
    },
]
