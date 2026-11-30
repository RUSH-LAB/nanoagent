# PolicyCheck Payment Ledger

Reconcile synthetic insurer payments against expected claim amounts at an inclusive posting-date cutoff. The task checks actual structured results with independent deterministic code; it does not assess agent prose or ask a model to judge correctness.

## Tools

- `reconcile_ledger` accepts `LedgerInput` and returns `LedgerOutput`. It reconstructs one complete balance for every claim, with exact event-accounting lists.
- `reconcile-ledger` is the agent task. The agent calls `reconcile_ledger` and submits the complete typed result. Business arithmetic runs in code.
- `reconcile-ledger-local` is the equivalent tool task for reproducible execution without a model or API key.

The input contains `as_of`, a list of claims (`claim_id`, `expected_cents`), and a list of event rows (`event_id`, `claim_id`, `posted_on`, `kind`, `amount_cents`, `reverses_id`). Every field is required, including an empty `reverses_id` on payment rows. Integer cents are strict: booleans, floats, strings, negative expected amounts, and nonpositive event amounts are rejected. Amounts are bounded by 10^12 cents; at most 200 claims and 1,000 event rows are accepted. Identifiers use `[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`. Dates must be valid Gregorian `YYYY-MM-DD` dates.

Rules:

1. An identical retransmission of an event ID is counted once and its ID appears once in `duplicate_event_ids`. An ID reused with different content invalidates the entire input. Equal amounts under different IDs are distinct payments.
2. A payment adds a strictly positive amount. A reversal references one payment on the same claim and cancels its entire amount. Partial reversals, references to reversals, cross-claim references, earlier reversals, and multiple distinct reversals of one payment are invalid. These rules apply to all supplied records, including future records.
3. `posted_on <= as_of` is included. Later events are excluded. Same-day reversals are permitted because their explicit target supplies ordering; input row order has no meaning.
4. `paid_cents` is the included payment sum minus included reversal sum. `balance_cents = expected_cents - paid_cents`. Zero is `balanced`, positive is `underpaid`, and negative is `overpaid`.
5. Each output contains exactly one row per claim, including claims with no events. All included, excluded, and retransmitted IDs must be complete, unique, and correct. List order is irrelevant to verification.

For example, payments of 300 and 200 cents toward a 1,000-cent expected claim produce 500 paid and 500 underpaid. Retransmitting the 300-cent event does not change this result. A future 100-cent event is listed as excluded.

The verifier uses a separately written set-based reconstruction: it removes the set of effectively reversed payments and sums the surviving payments. The tool uses signed event accumulation. The verifier imports no tool implementation, never calls an LLM, and checks every amount, status, event list, and claim identity. Shape errors fail at the typed contract boundary before semantic verification. Invalid inputs fail closed.

## Layout

```text
contract.py          Typed tools, tasks, event kinds, and balance statuses
nanoagent.yaml       Spec v0001 manifest, offline permissions, two task runners
src/plugin/         Original ledger implementation and MCP server
verifier/           Independent deterministic validation and reconciliation
tests/cases.py      Four manually calculated synthetic example inputs and outputs
tests/test_verifier.py  Positive, adversarial, malformed, and boundary tests
ui/                 Standard schema rendering
product/            Product description and original SVG icon
pyproject.toml      Python and dependency declarations
uv.lock             Locked dependencies
```

## Develop and run

Install Git, Python 3.12 or later, and `uv`. From this repository:

```bash
uv sync --frozen --extra dev
uv run pytest -q
uv run ruff check .
uv lock --check
```

The plugin needs no network hosts, API keys, downloaded datasets, or parent-workspace packages. The `.env` file is intentionally empty. Dependencies are installed from the committed lockfile; business inputs are supplied directly as typed JSON. The server command is `uv run --frozen python -m plugin`, with `NANOAGENT_WORKSPACE` supplied by NanoAgent. Run `reconcile-ledger-local` through NanoAgent for the deterministic task, or `reconcile-ledger` in RUSH Lab for agent orchestration. Tests and synthetic examples reproduce locally without platform credentials.

This is an original educational simulation, not a banking or insurance integration. It models full reversals only; it does not model partial refunds, currencies, settlement delays, fees, bank authentication, or policy interpretation. Input authenticity and the correctness of `expected_cents` are external assumptions. A complete input register is assumed. A verified balance proves correctness under these rules, not real-world financial correctness. Local tool execution is separate from a real RUSH Lab model run; publication and platform verdicts must be recorded independently. Execution evidence and reports are intentionally kept outside this plugin repository.
