"""Expense records: a person's or a company's transactions, and the expense reports made of them.

The tools (connector.json, all 3) are those Claw-Eval gives its agents for its finance service, in English as
tasks/T012_expense_report/task.yaml has them in https://github.com/claw-eval/claw-eval at 5680b8b1 (MIT, see LICENSE). The
service, mock_services/finance/server.py, copies no named product, so there is no maker's page to follow; it is no MCP
server either, and serverInfo is its FastAPI title without ``Mock``. As there, a list is in the data's order, ``total`` in
it counts the transactions, a date bounds it on either side and is itself in it, and an unknown id is an ordinary answer
that holds an ``error``.

The service submits whatever it is sent. Our choices, where a report would contradict the records:

  * a report needs a title and at least one transaction, each known, only once, and in no other report yet;
  * its total_amount must be the sum of its transactions' amounts, with their signs (a refund is below zero), and they must
    have one currency, which the answer names. What a floating-point sum adds (0.30000000000000004) is dropped;
  * a transaction that is in a report says so, with the report's title as ``report``, so that nobody reports it again unawares;
  * two transactions that look alike, one that is pending or cancelled, or a private one are the agent's to notice: the app
    takes them;
  * a date that is no date, and a start after the end, are refused; an empty date counts as not given;
  * the answer to a report leaves out ``content`` and ``report_type``, which no tool can set.

The data file: ``user`` {name, email}, whose records they are; ``transactions``; and maybe ``reports``, those handed in before.

  * A transaction has ``transaction_id``, ``date`` (2026-02-20, not after the run's date), ``amount`` (at most 2 decimals, not 0),
    ``currency`` (CNY), ``description``, and any of the texts in MAYBE, by Claw-Eval's names. An agent sees every field.
  * A report has ``title``, ``transactions`` (their ids), ``total_amount`` and ``timestamp`` (2026-02-20T09:30:00+00:00, UTC).
"""

import json
from datetime import UTC, date, datetime
from decimal import Decimal

from apps import App, ToolError, problem

MAYBE = (
    *("merchant", "category", "receipt_url", "type", "status", "reference", "notes", "department", "approved_by"),
    *("supplier", "cancel_reason", "customer_id", "customer_name", "related_item"),
)
TEXT = {"type": "string"}
FILLED = TEXT | {"pattern": "[^\\s]"}
AMOUNT = {"type": "number", "minimum": -(10**12), "maximum": 10**12}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}}


DATA = {
    "type": "object",
    "properties": {
        "user": {"type": "object", "properties": {"name": FILLED, "email": FILLED}, "required": ["name", "email"], "additionalProperties": False},
        "transactions": rows({"transaction_id": FILLED, "date": TEXT, "amount": AMOUNT, "currency": TEXT | {"pattern": "^[A-Z]{3}$"}, "description": TEXT}, dict.fromkeys(MAYBE, TEXT)),
        "reports": rows({"title": FILLED, "transactions": {"type": "array", "items": TEXT}, "total_amount": {"type": "number"}, "timestamp": TEXT}, {}),
    },
    "required": ["user", "transactions"],
    "additionalProperties": False,
}


def day(text: str, field: str) -> str:
    """``text`` when it is a date as 2026-02-20."""
    try:
        if date.fromisoformat(text).isoformat() == text:
            return text
    except ValueError:
        pass
    raise ToolError(f"{field}: {text!r} is not a date as YYYY-MM-DD")


class Expenses(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=UTC)
        self.known = {row["transaction_id"]: row for row in self.state["transactions"]}
        if len(self.known) != len(self.state["transactions"]):
            raise ValueError("transactions: two have the same transaction_id")
        self.reported: dict[str, str] = {}
        try:
            for row in self.state["transactions"]:
                amount = Decimal(str(row["amount"]))
                if day(row["date"], "date") > self.today.isoformat() or not amount or amount != round(amount, 2):
                    raise ToolError("its date is after the run's, or its amount is 0 or has more than 2 decimals")
            for row in self.state.get("reports", []):
                time = datetime.fromisoformat(row["timestamp"])
                if time.isoformat() != row["timestamp"] or time.utcoffset() is None or time.utcoffset() or time > self.now:
                    raise ToolError("its timestamp is not as 2026-02-20T09:30:00+00:00, or after the start of the run's date")
                self.check_report(row["transactions"], row["total_amount"])
                self.reported |= dict.fromkeys(row["transactions"], row["title"])
        except (ToolError, ValueError) as error:
            raise ValueError(f"{row.get('transaction_id', row.get('title'))}: {error}") from error

    def check_report(self, ids: list[str], total: float) -> tuple[float, str]:
        """The report's exact total and its currency; a ToolError when it contradicts the records."""
        if not ids:
            raise ToolError("transactions: a report needs at least one transaction ID")
        if unknown := [name for name in ids if name not in self.known]:
            raise ToolError(f"transactions: not found: {', '.join(unknown)}")
        if twice := sorted({name for name in ids if ids.count(name) > 1}):
            raise ToolError(f"transactions: listed more than once: {', '.join(twice)}")
        if taken := [f"{name} (in {self.reported[name]!r})" for name in ids if name in self.reported]:
            raise ToolError(f"transactions: already in a submitted report: {', '.join(taken)}")
        if len(currencies := sorted({self.known[name]["currency"] for name in ids})) > 1:
            raise ToolError(f"transactions: they are in {' and '.join(currencies)}; a report has one currency")
        exact, given = sum(Decimal(str(self.known[name]["amount"])) for name in ids), Decimal(str(total))
        if not given.is_finite() or abs(given - exact) > Decimal("0.0001"):
            raise ToolError(f"total_amount: {total} is not the sum of these {len(ids)} transactions, {exact:.2f} {currencies[0]}")
        return float(exact), currencies[0]

    def shown(self, row: dict) -> dict:
        return row | ({"report": self.reported[row["transaction_id"]]} if row["transaction_id"] in self.reported else {})

    def finance_list_transactions(self, start_date: str = "", end_date: str = "") -> dict:
        first = day(start_date, "start_date") if start_date else "0001-01-01"
        last = day(end_date, "end_date") if end_date else "9999-12-31"
        if first > last:
            raise ToolError(f"start_date {first} is after end_date {last}")
        found = [self.shown(row) for row in self.state["transactions"] if first <= row["date"] <= last]
        return {"transactions": found, "total": len(found)}

    def finance_get_transaction(self, transaction_id: str) -> dict:
        if transaction_id not in self.known:
            raise ToolError(json.dumps({"error": f"Transaction {transaction_id} not found"}, ensure_ascii=False), flagged=False)
        return self.shown(self.known[transaction_id])

    def finance_submit_report(self, title: str, transactions: list[str], total_amount: float) -> dict:
        if not title.strip():
            raise ToolError("title: a report needs a title")
        total, currency = self.check_report(transactions, total_amount)
        report = {"title": title, "transactions": transactions, "total_amount": total, "timestamp": self.now.isoformat()}
        self.state.setdefault("reports", []).append(report)
        return {"status": "submitted", "report": report | {"currency": currency}}
