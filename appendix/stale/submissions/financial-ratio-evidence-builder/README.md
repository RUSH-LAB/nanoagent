# Financial Ratio Evidence Builder

A closed-corpus NanoAgent challenge that builds cited components and calculates one of two supported ratios from entirely fictional financial facts.

## Tools

| Name | Purpose |
|---|---|
| `list_financial_facts` | Lists value-free source metadata for an exact company or all companies. |
| `read_financial_fact` | Reads one complete synthetic fact excerpt. |
| `calculate-ratio` | Agent task returning exact cited components, status, and ratio. |

Only `current_ratio` and `return_on_assets_percent` are accepted. Current ratio is target-year-end current assets divided by target-year-end current liabilities. ROA is full-year net income divided by the average of previous-year-end and target-year-end total assets, times 100. Scales normalize to currency units, all components must share a currency, and the final result uses decimal `ROUND_HALF_UP` to two places.

Missing or currency-incompatible components produce `missing_components` with an empty component list. A nonpositive denominator produces `undefined_denominator` with the complete evidence but no ratio. Negative net income remains calculable.

Example input: `{"company":"Aquila Stores","fiscal_year":"FY2024","ratio":"current_ratio"}`

Expected output: `{"status":"calculated","components":[{"metric":"Current assets","fiscal_year":"FY2024","source_id":"AS24-CA","normalized_value":"200000000.00","currency":"USD"},{"metric":"Current liabilities","fiscal_year":"FY2024","source_id":"AS24-CL","normalized_value":"100000000","currency":"USD"}],"ratio_value":"2.00"}`

## Layout

`verifier/fixtures.py` contains 17 fixed fictional facts. Tools expose evidence; the verifier independently enforces periods, opening-assets rules, currencies, normalization, component order, citations, denominator handling, and arithmetic.

## Develop and run

In Ubuntu/WSL run `uv sync --extra dev --frozen`, `uv run --frozen pytest`, and `uv run --frozen ruff check .`; inspect with the installed NanoAgent `plugin inspect` command.

Limitations: exact identifiers, only two formulas, fixed structured facts, no real filings/PDFs, no cross-currency conversion, and no proof of tool use solely from the final output.
