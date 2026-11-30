# Restatement Aware Growth Calculator

An exact, closed-corpus NanoAgent challenge using entirely fictional annual revenue filings. It selects the latest filing published on or before a cutoff, including amendments, normalizes compatible scales, and calculates growth without network access.

## Tools

| Name | Purpose |
|---|---|
| `list_revenue_filings` | Lists value-free source metadata for an exact company, or all sources for an empty company. |
| `read_revenue_filing` | Reads one complete synthetic excerpt. Unknown IDs fail. |
| `calculate-growth` | Agent task selecting two applicable facts and submitting normalized growth. |

Inputs are exact company, earlier/later `FY####`, and ISO `YYYY-MM-DD` cutoff strings. Fiscal years must use four ASCII digits and the earlier year must be strictly less than the later year. The cutoff must be a real Gregorian calendar date; malformed and impossible dates are invalid inputs. For each year, the unique latest publication date not after the cutoff wins. Values normalize to currency units (`thousand × 1000`, `million × 1000000`). Currencies must match. Growth is `(later-earlier)/earlier*100`, rounded to two decimals using decimal `ROUND_HALF_UP`.

`missing_evidence` requires every output string empty. `undefined_base` applies when the selected earlier revenue is zero or negative and retains both citations, normalized values, and currency while leaving growth empty. All records and excerpts explicitly identify themselves as fictional and synthetic.

Example input: `{"company":"Northstar Analytics","earlier_year":"FY2023","later_year":"FY2024","as_of_date":"2025-05-01"}`

Expected output: `{"status":"calculated","earlier_source_id":"NA23-AMEND","later_source_id":"NA24-ORIG","earlier_value":"110000000","later_value":"132000000.00","currency":"USD","growth_percent":"20.00"}`

## Layout

`contract.py` defines schemas; `src/plugin/` exposes evidence; `verifier/fixtures.py` is the authoritative 10-record corpus; `verifier/` independently selects, normalizes, and calculates with `Decimal`; and `tests/` covers amendments, cutoffs, scales, declines, zero/negative bases, missing evidence, malformed output, and tools.

## Develop and run

From Ubuntu/WSL: `uv sync --extra dev --frozen`, then `uv run --frozen pytest` and `uv run --frozen ruff check .`. Inspect with NanoAgent's existing environment using `nanoagent plugin inspect <folder>`.

Limitations: fixed structured records, exact identifiers, annual revenue only, same-currency scale normalization only, no real filing/PDF parsing, and no proof of tool use from a correct final citation alone.
