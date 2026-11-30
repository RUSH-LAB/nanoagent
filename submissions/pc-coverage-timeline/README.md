# Policy Coverage Timeline

Resolve synthetic claim events against dated base-policy versions and endorsements. This original course task tests temporal selection, category matching and ambiguity handling. All facts arrive in typed structured JSON; no network access, credentials or natural-language interpretation is involved.

## Tools

| Tool | Input → output | Purpose |
| --- | --- | --- |
| `resolve_coverage` | `CoverageInput` → `CoverageOutput` | Select every claim's active base version and merge compatible endorsements |

| Task | Runner | Behavior |
| --- | --- | --- |
| `resolve-coverage` | `agent` | Call `resolve_coverage`, then submit the complete structured result |
| `resolve-coverage-local` | `tool` | Execute the same computation without a model |

The verifier independently checks every returned claim, candidate version, endorsement ID, conflict field and term. The tool uses Python Gregorian date parsing; the verifier uses a separate pure Gregorian validator and canonical ISO string interval comparisons. Neither uses an LLM. Claim result order may vary, but candidate, endorsement and conflict lists must be ascending by ID/field value.

Rules:

- Intervals include the start and exclude the end; a null end is open. Policy ID **and** category must match.
- Exactly one active base version is required. Zero gives `missing`; more than one gives `overlap`. These outputs have no selected version, endorsements, conflict fields or terms.
- With one base, every matching active endorsement applies. Different simultaneous values for the same field give `endorsement_conflict`. The selected base and active endorsement IDs remain visible, but no terms are asserted. No arbitrary tie-break resolves ambiguity.
- Compatible endorsements replace specified base fields. Identical simultaneous overrides are compatible.
- IDs contain 1..64 ASCII letters/digits or `_.:-`, with an alphanumeric first character. Version, endorsement and claim IDs are independently unique. Dates are strict `YYYY-MM-DD`, years 0001..9999.
- Each input collection has at most 1000 records. Money is nonnegative integer cents up to 10^12; coinsurance is integer 0..10000 basis points. Each endorsement replaces one to three distinct fields. Invalid inputs raise an error; partial answers are never substituted.
- Empty collections are valid. An unknown policy is a legitimate `missing` resolution.

## Layout

`contract.py` declares typed inputs/outputs. `nanoagent.yaml` registers the tool and both runners. `src/plugin/coverage.py` computes results; `verifier/coverage.py` independently audits them. `src/plugin/__main__.py` serves MCP. `tests/cases.py` supplies three synthetic, hand-calculated fixtures; `tests/test_verifier.py` attacks wrong, incomplete, duplicated and malformed results. `ui/` uses the host schema renderer; `product/` contains marketplace metadata. `pyproject.toml` and `uv.lock` define the reproducible environment.

Actual run logs and the course report belong outside this repository. Public fixtures are reproducibility examples, not a secret benchmark oracle.

## Develop and run

Requires Git, uv and Python 3.12 or later. The checked-in lock pins dependency versions and slimconfig's Git revision.

```bash
uv sync --frozen --extra dev
uv run pytest -q
uv run ruff check .
uv lock --check
```

Inspect with a separately installed NanoAgent: `nanoagent plugin inspect /path/to/pc-coverage-timeline`. Runtime is `[uv, run, --frozen, python, -m, plugin]`; NanoAgent supplies `NANOAGENT_WORKSPACE`. `.env` is intentionally empty and permitted network hosts are `[]`. Choose `resolve-coverage-local` for deterministic offline execution or `resolve-coverage` for a configured agent session. Local tool success does not establish model execution or RUSH Lab publication.

Limitations: this is a finite, structured insurance simulation. It does not extract PDFs, interpret legal precedence, process cancellations/proration, or determine real insurance coverage. Every event is resolved independently. Fixed input size limits bound computation. Package checks, verifier tests, actual model runs and marketplace publication are distinct validation steps.
