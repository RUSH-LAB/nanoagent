# PolicyCheck Evidence Audit

Audit exact field provenance on synthetic document pages with an explicit `key=value` grammar. A quote must identify the correct page, exist as a complete source line, and bind the claimed key to the claimed value without conflicting values on that page.

## Tools

- `audit_evidence` accepts `AuditInput` and returns `AuditOutput`, with one finding for every claimed fact and exact summary counts.
- `audit-evidence` is the agent task: call the tool with the complete task input and submit its complete typed result.
- `audit-evidence-local` is the equivalent direct tool task, requiring no model or API key.

`AuditInput` contains `documents` and `facts`. Each document has a unique `document_id` and pages containing `page` and `text`. Each fact has `fact_id`, `document_id`, `page`, `key`, `value`, and `quote`. All fields are required. IDs use `[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`; field keys use `[a-z][a-z0-9_]{0,63}`. Page numbers are integers in 1..10,000, unique within a document. Booleans and floats cannot stand for page numbers. Facts may deliberately reference absent documents or pages, which produces an audit finding rather than an invalid input.

Limits are 100 documents, 100 pages per document, 200,000 Unicode code points per page, 1,000 facts, 2,000 code points per claimed value, and 4,000 per quote. Fact values cannot contain CR or LF. Empty values are valid. Empty quotes mean missing evidence.

The grammar is a lowercase ASCII key followed by the first `=` and its exact value. For example, `code=a=b` binds `code` to `a=b`; `note=` binds an empty value. Page text is separated with Python `str.splitlines()`. All whitespace and Unicode code points within each resulting line are significant. There is no trimming, Unicode normalization, substring matching, OCR, or natural-language inference. Non-grammar prose lines are allowed on a page but cannot support a field fact.

Findings follow this exact first-applicable priority:

1. `missing_document`: the named document does not exist.
2. `missing_page`: the document exists but its named page does not.
3. `missing_quote`: the quote is empty.
4. `quote_mismatch`: the quote is not equal to any complete source line.
5. `malformed_quote`: the existing quoted line does not follow the field grammar.
6. `key_mismatch`: the quoted line binds a different key.
7. `value_mismatch`: the quoted line has a different exact value.
8. `source_conflict`: the requested key has more than one distinct value on that source page.
9. `supported`: every check passes.

`observed_values` always lists the distinct values of the fact's requested key on its source page, including for rejected facts. It is empty if the document/page is absent or that key has no grammar-valid lines. Repeated identical source values are harmless; two distinct values are conflicting. Output fact order and observed-value order are irrelevant, but duplicate output facts and repeated observed values are rejected. Exactly one finding per input fact and exact supported/rejected counts are required.

The tool partitions each source line at the first equals sign. The independently written verifier uses full-line regular-expression captures to reconstruct each expected finding. It does not import tool logic and never calls a model. Typed schema checks reject missing/malformed fields; the verifier checks actual provenance and complete result coverage. A real quote from the wrong field cannot pass merely because its text exists on the page.

## Layout

```text
contract.py          Typed documents, pages, facts, findings, and task declarations
nanoagent.yaml       Spec v0001 manifest and offline task runners
src/plugin/         Original exact-line audit implementation and MCP server
verifier/           Independent deterministic regex-based provenance checks
tests/cases.py      Four hand-specified synthetic example inputs and outputs
tests/test_verifier.py  Correctness, attack, malformed, and boundary tests
ui/                 Standard schema rendering
product/            Product description and original SVG icon
pyproject.toml      Python and dependency declarations
uv.lock             Locked dependencies
```

## Develop and run

Install Git, Python 3.12 or later, and `uv`, then run:

```bash
uv sync --frozen --extra dev
uv run pytest -q
uv run ruff check .
uv lock --check
```

No parent-workspace package, network host, API key, downloaded dataset, or mutable external service is required. `.env` is intentionally empty. Inputs are self-contained typed JSON; dependencies come from the committed lockfile. NanoAgent launches `uv run --frozen python -m plugin` and supplies `NANOAGENT_WORKSPACE`. Use `audit-evidence-local` for deterministic execution or `audit-evidence` in RUSH Lab for model orchestration. Local tests run without platform credentials.

This task proves exact provenance only under the specified synthetic field grammar. It does not determine whether a source document is truthful, infer arbitrary natural-language entailment, compare values across pages, select effective policy versions, or parse PDF/OCR content. Conflicts are scoped to the named source page. Its verdict must not be represented as semantic fact checking of unrestricted insurance documents. Local tool tests, RUSH Lab publication, and real model-run verdicts are separate evidence. Runtime logs and reports belong outside this plugin repository.
