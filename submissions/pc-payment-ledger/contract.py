"""Typed synthetic ledger inputs and reconciliation results; declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    RECONCILE_LEDGER = "reconcile_ledger"


class Task(Enum):
    RECONCILE_LEDGER = "reconcile-ledger"
    RECONCILE_LEDGER_LOCAL = "reconcile-ledger-local"


class EventKind(Enum):
    PAYMENT = "payment"
    REVERSAL = "reversal"


class BalanceStatus(Enum):
    BALANCED = "balanced"
    UNDERPAID = "underpaid"
    OVERPAID = "overpaid"


@dataclass
class Claim(Output):
    claim_id: Annotated[str, "Unique nonempty ASCII identifier"]
    expected_cents: Annotated[int, "Nonnegative expected insurer payment in integer cents"]


@dataclass
class Event(Output):
    event_id: Annotated[str, "Unique logical event ID; identical repeated rows are retransmissions"]
    claim_id: Annotated[str, "Existing claim receiving the payment or reversal"]
    posted_on: Annotated[str, "Valid Gregorian date YYYY-MM-DD; cutoff is inclusive"]
    kind: Annotated[EventKind, "Payment adds funds; reversal fully cancels one earlier payment"]
    amount_cents: Annotated[int, "Positive integer cents; a reversal equals its payment amount"]
    reverses_id: Annotated[str, "Empty for payment; payment event ID for a full reversal"]


@dataclass
class LedgerInput(Output):
    as_of: Annotated[str, "Inclusive ledger cutoff as a valid YYYY-MM-DD Gregorian date"]
    claims: Annotated[list[Claim], "Zero to 200 uniquely identified expected claim payments"]
    events: Annotated[list[Event], "Zero to 1000 input event rows, including retransmissions"]


@dataclass
class ClaimBalance(Output):
    claim_id: Annotated[str, "The reconciled claim"]
    expected_cents: Annotated[int, "Expected insurer payment, copied from the claim"]
    paid_cents: Annotated[int, "Net payment after full reversals posted on or before the cutoff"]
    balance_cents: Annotated[int, "Expected minus net paid; negative means overpayment"]
    status: Annotated[BalanceStatus, "Classification of the signed balance"]
    included_event_ids: Annotated[list[str], "Unique payment and reversal events included at the cutoff"]
    excluded_event_ids: Annotated[list[str], "Unique events excluded solely because posted after the cutoff"]
    duplicate_event_ids: Annotated[list[str], "IDs occurring more than once as identical input rows"]


@dataclass
class LedgerOutput(Output):
    balances: Annotated[list[ClaimBalance], "Exactly one complete reconciliation for each input claim"]


TOOLS = {Tool.RECONCILE_LEDGER: (LedgerInput, LedgerOutput)}
TASKS = {
    Task.RECONCILE_LEDGER: (LedgerInput, LedgerOutput),
    Task.RECONCILE_LEDGER_LOCAL: (LedgerInput, LedgerOutput),
}
