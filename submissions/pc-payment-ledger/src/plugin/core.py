"""Synthetic full-reversal ledger implementation. No network or filesystem access."""

import re
from collections import Counter
from datetime import date
from pathlib import Path

from contract import BalanceStatus, ClaimBalance, EventKind, LedgerInput, LedgerOutput

MAX_CENTS = 10**12


def valid_date(text):
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def validate(value):
    if not valid_date(value.as_of):
        raise ValueError("as_of must be a valid YYYY-MM-DD date")
    if len(value.claims) > 200 or len(value.events) > 1000:
        raise ValueError("input exceeds the 200-claim/1000-event bound")
    claims = {}
    for claim in value.claims:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", claim.claim_id):
            raise ValueError("invalid claim_id")
        if claim.claim_id in claims:
            raise ValueError("duplicate claim_id")
        if type(claim.expected_cents) is not int or not 0 <= claim.expected_cents <= MAX_CENTS:
            raise ValueError("expected_cents must be bounded nonnegative integer cents")
        claims[claim.claim_id] = claim
    unique = {}
    for event in value.events:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", event.event_id):
            raise ValueError("invalid event_id")
        if event.claim_id not in claims or not valid_date(event.posted_on):
            raise ValueError("event needs an existing claim and valid posted_on")
        if type(event.amount_cents) is not int or not 0 < event.amount_cents <= MAX_CENTS:
            raise ValueError("event amount must be bounded positive integer cents")
        if not isinstance(event.kind, EventKind):
            raise TypeError("unknown event kind")
        if event.kind is EventKind.PAYMENT and event.reverses_id:
            raise ValueError("payment cannot reverse another event")
        if event.event_id in unique and unique[event.event_id] != event:
            raise ValueError("conflicting event ID")
        unique[event.event_id] = event
    reversed_ids = set()
    for event in unique.values():
        if event.kind is EventKind.REVERSAL:
            payment = unique.get(event.reverses_id)
            if payment is None or payment.kind is not EventKind.PAYMENT:
                raise ValueError("reversal must reference a payment")
            if payment.claim_id != event.claim_id or payment.amount_cents != event.amount_cents:
                raise ValueError("reversal must fully cancel its own claim's payment")
            if event.posted_on < payment.posted_on or payment.event_id in reversed_ids:
                raise ValueError("payment cannot be reversed earlier or more than once")
            reversed_ids.add(payment.event_id)
    return unique


def reconcile_ledger(value: LedgerInput, workspace: Path) -> LedgerOutput:
    unique = validate(value)
    frequencies = Counter(event.event_id for event in value.events)
    balances = []
    for claim in value.claims:
        relevant = [event for event in unique.values() if event.claim_id == claim.claim_id]
        active = [event for event in relevant if event.posted_on <= value.as_of]
        net = sum(event.amount_cents * (1 if event.kind is EventKind.PAYMENT else -1) for event in active)
        balance = claim.expected_cents - net
        status = (
            BalanceStatus.BALANCED
            if balance == 0
            else (BalanceStatus.UNDERPAID if balance > 0 else BalanceStatus.OVERPAID)
        )
        balances.append(
            ClaimBalance(
                claim.claim_id,
                claim.expected_cents,
                net,
                balance,
                status,
                sorted(event.event_id for event in active),
                sorted(event.event_id for event in relevant if event.posted_on > value.as_of),
                sorted(event.event_id for event in relevant if frequencies[event.event_id] > 1),
            )
        )
    return LedgerOutput(balances)
