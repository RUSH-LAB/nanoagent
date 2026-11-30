# Cash Flow Bridge Auditor

A deterministic NanoAgent auditing task for entirely fictional annual cash-flow statements. It compares a proposed bridge against fixed evidence; it is not payment matching.

## Tools

| Name | Purpose |
|---|---|
| `list_cash_records` | Lists value-free authoritative record metadata for one company or all companies. |
| `read_cash_record` | Reads one complete synthetic cash-flow excerpt. |
| `audit-cash-bridge` | Audits all six proposed bridge fields and reports exact corrections. |

The identity is `closing_cash = opening_cash + operating + investing + financing + fx_effect`. All amounts are finite signed ASCII decimal strings in USD million. Each amount is limited to 64 characters, an absolute value of `1e18`, and a parsed decimal exponent from `-18` through `18`, inclusive; non-finite values and inputs outside these bounds are invalid. The exponent is checked before arithmetic. These limits bound verifier arithmetic and fixed-point output size. The output lists every factually mismatched field exactly once in this order: opening, operating, investing, financing, FX, closing. Each issue preserves the proposed string and cites the authoritative correction.

`proposed_residual` is defined as proposed closing minus the sum of the other five proposed fields, calculated with `Decimal` and printed without exponent notation. An internally balanced proposal may still be factually wrong. `corrected_closing_cash` is the authoritative closing value.

Example input: `{"company":"Aurora Media","fiscal_year":"FY2024","opening_cash":"100","operating":"40","investing":"-20","financing":"10","fx_effect":"-5","closing_cash":"135"}`

Expected output: `{"status":"mismatches_found","issues":[{"field":"operating","proposed_value":"40","authoritative_value":"50","source_id":"AM24-OP"}],"corrected_closing_cash":"135","proposed_residual":"10"}`

## Layout

The authoritative fixture contains four complete six-record bridges (24 records). Tools expose records, while the verifier independently calculates the exact issue set, corrections, citations, authoritative closing cash, and proposal residual.

## Develop and run

In Ubuntu/WSL run `uv sync --extra dev --frozen`, `uv run --frozen pytest`, and `uv run --frozen ruff check .`; inspect with NanoAgent `plugin inspect`.

Limitations: fixed exact identifiers, USD-million synthetic facts only, one annual bridge formula, no real statements or payment reconciliation, and no proof of tool usage from the final citations alone.
