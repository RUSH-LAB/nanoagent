# Specification: the simulated expense records app

Written 25 December 2026. Nobody signed in, nothing from a cloned repository was run. Built on branch `app-money`, `apps/expenses/`.

## Connector

**Claw-Eval's finance service**, https://github.com/claw-eval/claw-eval at `5680b8b1` (MIT, LICENSE kept): the tool definitions of `tasks/T012_expense_report/task.yaml` (English), the behaviour of `mock_services/finance/server.py`. It copies no named product and no other connector exists for it. It is not an MCP server: `serverInfo` is its FastAPI title without "Mock".

## Tools: 3 of 3

`finance_list_transactions` (start_date, end_date), `finance_get_transaction`, `finance_submit_report` (title, transactions, total_amount). 24 of Claw-Eval's tasks use the first two (reconciliation, procurement, complaints), 2 the third.

## Rules

There is no maker's page. From the service: data order, inclusive dates, `total` counts transactions, an unknown id is an ordinary answer with `error`. All else is our choice:

- A report needs a title and known transactions, each once, none in another report, of one currency.
- `total_amount` is taken as given, right or wrong, as the service does (the manager's decision): a verifier can catch wrong adding.
- A reported transaction shows `report`, the report's title.
- Look-alike, pending, cancelled or private transactions are accepted: noticing them is the agent's work.
- A made-up date and a start after the end are refused; an empty date is not given.
- The answer to a report leaves out `content` and `report_type`, which no tool sets.

## Data a case supplies

```json
{"user": {"name": "Li Wei", "email": "li@example.com"},
 "transactions": [{"transaction_id": "txn_001", "date": "2026-02-20", "amount": 328.00, "currency": "CNY", "merchant": "Quanjude Roast Duck", "category": "", "description": "Client dinner", "receipt_url": "receipts/txn_001.jpg"}],
 "reports": [{"title": "January", "transactions": ["txn_000"], "total_amount": 20, "timestamp": "2026-02-01T09:00:00+00:00"}]}
```

`reports` may be left out. Other texts a transaction may have: type, status, reference, notes, department, approved_by, supplier, cancel_reason, customer_id, customer_name, related_item.
