"""Independent set-based reconstruction; does not import the running-sum tool."""

import re

from contract import EventKind


def result(valid, message, **details):
    return {"valid": bool(valid), "score": float(bool(valid)), "message": message, "details": details}


def date_ok(text):
    if not isinstance(text, str) or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None:
        return False
    year, month, day = [int(part) for part in text.split("-")]
    if not 1 <= year <= 9999 or not 1 <= month <= 12:
        return False
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    lengths = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= day <= lengths[month - 1]


def identifier(text):
    return isinstance(text, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", text) is not None


def event_tuple(event):
    return (event.claim_id, event.posted_on, event.kind, event.amount_cents, event.reverses_id)


def check_input(value):
    try:
        if not date_ok(value.as_of) or len(value.claims) > 200 or len(value.events) > 1000:
            return result(False, "Invalid cutoff or input size")
        claims = [claim.claim_id for claim in value.claims]
        if len(claims) != len(set(claims)) or not all(identifier(name) for name in claims):
            return result(False, "Invalid or repeated claim ID")
        if any(
            type(claim.expected_cents) is not int or not 0 <= claim.expected_cents <= 10**12 for claim in value.claims
        ):
            return result(False, "Invalid expected cents")
        rows = {}
        for event in value.events:
            if not identifier(event.event_id) or event.claim_id not in claims or not date_ok(event.posted_on):
                return result(False, "Invalid event identity, claim, or date")
            if type(event.amount_cents) is not int or not 0 < event.amount_cents <= 10**12:
                return result(False, "Invalid event cents")
            if event.kind not in (EventKind.PAYMENT, EventKind.REVERSAL):
                return result(False, "Invalid event kind")
            if event.kind == EventKind.PAYMENT and event.reverses_id != "":
                return result(False, "Payment carries a reversal reference")
            if event.event_id in rows and event_tuple(rows[event.event_id]) != event_tuple(event):
                return result(False, "Conflicting event ID")
            rows[event.event_id] = event
        references = []
        for event in rows.values():
            if event.kind == EventKind.REVERSAL:
                target = rows.get(event.reverses_id)
                if target is None or target.kind != EventKind.PAYMENT:
                    return result(False, "Reversal target is not a payment")
                if (
                    event.claim_id != target.claim_id
                    or event.amount_cents != target.amount_cents
                    or event.posted_on < target.posted_on
                ):
                    return result(False, "Reversal violates claim, amount, or chronology")
                references.append(event.reverses_id)
        if len(references) != len(set(references)):
            return result(False, "Payment reversed more than once")
        return result(True, "Valid synthetic ledger")
    except (AttributeError, TypeError, ValueError):
        return result(False, "Malformed ledger input")


def check_output(arguments, output):
    valid_input = check_input(arguments)
    if not valid_input["valid"]:
        return valid_input
    try:
        if len(output.balances) != len(arguments.claims):
            return result(False, "Output must cover every claim exactly once")
        observed = {}
        for row in output.balances:
            if row.claim_id in observed:
                return result(False, "Duplicate output claim")
            observed[row.claim_id] = row
        unique = {event.event_id: event for event in arguments.events}
        for claim in arguments.claims:
            if claim.claim_id not in observed:
                return result(False, "Missing output claim")
            row = observed[claim.claim_id]
            events = {key: event for key, event in unique.items() if event.claim_id == claim.claim_id}
            included = {key for key, event in events.items() if event.posted_on <= arguments.as_of}
            excluded = set(events) - included
            reversed_payments = {
                event.reverses_id
                for key, event in events.items()
                if key in included and event.kind == EventKind.REVERSAL
            }
            net = sum(
                event.amount_cents
                for key, event in events.items()
                if key in included and event.kind == EventKind.PAYMENT and key not in reversed_payments
            )
            balance = claim.expected_cents - net
            status = "balanced" if balance == 0 else ("underpaid" if balance > 0 else "overpaid")
            duplicated = {key for key in events if sum(event.event_id == key for event in arguments.events) > 1}
            fields = [
                (row.included_event_ids, included),
                (row.excluded_event_ids, excluded),
                (row.duplicate_event_ids, duplicated),
            ]
            if any(len(values) != len(set(values)) or set(values) != expected for values, expected in fields):
                return result(False, "Incorrect event accounting", claim_id=claim.claim_id)
            amounts = [(row.expected_cents, claim.expected_cents), (row.paid_cents, net), (row.balance_cents, balance)]
            if any(type(actual) is not int or actual != expected for actual, expected in amounts):
                return result(False, "Incorrect integer-cent balance", claim_id=claim.claim_id)
            if row.status.value != status:
                return result(False, "Incorrect balance classification", claim_id=claim.claim_id)
        return result(True, "Every claim, cent, classification, and event ID verified")
    except (AttributeError, TypeError, ValueError):
        return result(False, "Malformed ledger output")
