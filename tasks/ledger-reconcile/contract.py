"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_STATEMENT = "get_statement"
    GET_BOOKS = "get_books"
    SAVE_RECONCILIATION = "save_reconciliation"
    PIN_RECONCILIATION = "pin_reconciliation"


class Task(Enum):
    RECONCILE_MONTH = "reconcile-month"


class Processor(Enum):
    STRIPE = "stripe"
    SQUARE = "square"
    PAYPAL = "paypal"


CASE = "Which month to reconcile, a case number from 0 to 999; every case is a fixed month of one small business"
BANK_ID = "A bank line's id, b01 to b16: a label, not its place in the statement"
ENTRY_ID = "A book entry's id, e01 to e24: a label, not its place in the ledger"
AMOUNT = "In dollars, to the cent: money in is positive, money out negative"


@dataclass
class CaseInput(Output):
    case: Annotated[int, CASE]


@dataclass
class FeeRule(Output):
    processor: Annotated[Processor, "The card processor"]
    percent: Annotated[float, "Its fee's share of each card payment, in percent"]
    fixed: Annotated[float, "Its fee's fixed part per card payment, in dollars"]
    rule: Annotated[str, "The rule in words"]


@dataclass
class BankLine(Output):
    id: Annotated[str, BANK_ID]
    date: Annotated[str, "The day the bank posted it, YYYY-MM-DD"]
    descriptor: Annotated[str, "The text the bank shows for it, as the bank wrote it"]
    amount: Annotated[float, AMOUNT]
    processor: Annotated[
        Processor | None,
        "For a card processor's payout: the processor, which paid each card payment in it less its fee; null otherwise",
    ]


@dataclass
class StatementOutput(Output):
    case: Annotated[int, "The case number, as asked"]
    account: Annotated[str, "The business and its checking account"]
    period_start: Annotated[str, "The statement's first day, YYYY-MM-DD"]
    period_end: Annotated[str, "The statement's last day, YYYY-MM-DD"]
    fee_rules: Annotated[list[FeeRule], "How much each card processor keeps of each card payment it pays out"]
    lines: Annotated[list[BankLine], "Every line of the month's bank statement, in date order"]


@dataclass
class BookEntry(Output):
    id: Annotated[str, ENTRY_ID]
    date: Annotated[str, "The day the business booked it, YYYY-MM-DD"]
    memo: Annotated[str, "What the bookkeeper wrote"]
    vendor: Annotated[str, "Who was paid, or who paid"]
    amount: Annotated[float, AMOUNT]


@dataclass
class BooksOutput(Output):
    case: Annotated[int, "The case number, as asked"]
    period_start: Annotated[str, "The month's first day, YYYY-MM-DD"]
    period_end: Annotated[str, "The month's last day, YYYY-MM-DD"]
    entries: Annotated[list[BookEntry], "Every entry the business booked to its checking account that month, in date order"]


@dataclass
class Match(Output):
    bank: Annotated[str, "The bank line's id"]
    entries: Annotated[list[str], "The ids of the book entries it pays: one, or two for a split payment"]


@dataclass
class SaveInput(Output):
    case: Annotated[int, CASE]
    matches: Annotated[list[Match], "Every bank line that pays book entries, with the entries it pays"]
    unmatched_bank: Annotated[list[str], "The ids of the bank lines no book entry records"]
    unmatched_books: Annotated[list[str], "The ids of the book entries no bank line pays"]


@dataclass
class ReceiptOutput(Output):
    case: Annotated[int, "The case number"]
    receipt: Annotated[str, "The saved reconciliation's file, relative to the workspace"]
    digest: Annotated[str, "SHA-256 of the saved reconciliation"]
    matched: Annotated[int, "How many bank lines it matches to book entries"]
    unmatched_bank: Annotated[int, "How many bank lines it leaves unmatched"]
    unmatched_books: Annotated[int, "How many book entries it leaves unmatched"]


@dataclass
class Party(Output):
    id: Annotated[str, "A bank line's or book entry's id"]
    counterparty: Annotated[
        str,
        "Who it is with, as far as its own text can tell: a vendor or customer, or a processor or channel when the"
        " bank's text names only that",
    ]


@dataclass
class PinOutput(Output):
    case: Annotated[int, "The case number, as asked"]
    generator: Annotated[int, "The version of the case generator that made the case"]
    case_sha256: Annotated[str, "SHA-256 of the case's statement and books as the tools show them"]
    pinned_at: Annotated[str, "When the answer key was pinned, UTC, YYYY-MM-DDTHH:MM:SS.mmmZ"]
    prior_runs: Annotated[list[str], "The runs whose receipts were already in the workspace when the key was pinned"]
    account: Annotated[str, "The business and its checking account"]
    period_start: Annotated[str, "The statement's first day, YYYY-MM-DD"]
    period_end: Annotated[str, "The statement's last day, YYYY-MM-DD"]
    fee_rules: Annotated[list[FeeRule], "The card processors' fee rules"]
    lines: Annotated[list[BankLine], "The bank statement, as get_statement shows it"]
    entries: Annotated[list[BookEntry], "The books, as get_books shows them"]
    parties: Annotated[list[Party], "Each bank line's and book entry's counterparty, bank lines first"]
    matches: Annotated[list[Match], "The true matching, by bank line id"]
    unmatched_bank: Annotated[list[str], "The bank lines no book entry records"]
    unmatched_books: Annotated[list[str], "The book entries no bank line pays"]


TOOLS = {
    Tool.GET_STATEMENT: (CaseInput, StatementOutput),
    Tool.GET_BOOKS: (CaseInput, BooksOutput),
    Tool.SAVE_RECONCILIATION: (SaveInput, ReceiptOutput),
    Tool.PIN_RECONCILIATION: (CaseInput, PinOutput),
}
TASKS = {Task.RECONCILE_MONTH: (CaseInput, ReceiptOutput)}
