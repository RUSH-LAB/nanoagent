# Ledger Reconcile

A `nanoagent.plugin/v0001` plugin. A model reconciles one month of a small
business's bank statement against its books: it decides which bank line pays
which book entries when the bank's descriptor is cryptic (`AMZN MKTP US*2K3L81`
is "Amazon – printer paper", `SQ *BLUE BOTTLE COFFEE` is "Coffee for client
meeting", `ACH DEBIT GUSTO NET … PAYROLL` is the payroll), and which items have
no counterpart. Tools handle every rule; a deterministic verifier grades the
judgment against the true matching of a seeded generator that the model never
sees.

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_statement` | Shows a case's bank statement: each line's id, posting date, descriptor, amount and, for a card processor's payout, the processor; with the processors' fee rules | `src/plugin/tools.py` |
| `get_books` | Shows the case's book entries for the month: id, booking date, memo, vendor or customer, amount | `src/plugin/tools.py` |
| `save_reconciliation` | Checks a reconciliation against the rules and either refuses it, listing every problem, or saves it as this run's receipt and returns a short summary | `src/plugin/tools.py`, `src/plugin/reconcile.py` |
| `pin_reconciliation` | Generates the case's true matching and each item's counterparty; the task's reference, run out of the model's sight | `src/plugin/tools.py`, `src/plugin/ledger.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `reconcile-month` | Matches a month's bank lines to the book entries they pay and lists the unmatched ones | `agent`, with `get_statement`, `get_books`, `save_reconciliation`; reference `pin_reconciliation` |

The input is a case number from 0 to 999. The agent reads both sides (one
step), saves the whole reconciliation in one `save_reconciliation` call (one
more if the tool refuses it), and submits the summary the tool returned:
`{case, receipt, digest, matched, unmatched_bank, unmatched_books}`. That is
at most four tool calls and `submit`, within the six model requests a task
may make, and the submission is a few dozen tokens: the reconciliation itself
is read back from the receipt.

### The rules (in code) and the judgment (the model's)

`save_reconciliation` refuses a reconciliation unless every bank line and
book entry appears exactly once (in a match, or as unmatched), each match
pays one or two entries and at most one bank line pays two, each bank line
posts 0 to 3 days after every entry it pays, and its amount is its entries'
total; for a processor payout, the total of each entry less the processor's
fee (Stripe 2.9% + $0.30, Square 2.6% + $0.15, PayPal 3.49% + $0.49; the
percent rounded half up to the cent). A refusal lists each problem by id
("b04 is -45.00, but e09 is -59.99"), so the agent can fix it in one call.

What no rule decides is who each line is with. Every case contains two tie
groups whose entries share one amount and whose bank lines all fall within
the date window of all the group's entries, so the rules allow either
pairing; only the descriptor against the vendor and memo tells them apart.
The groups are chosen to be confusable: `AMZN MKTP` and `AMAZON WEB SERVICES`,
`SQ *` (a Square shop) and `SQSP*` (Squarespace), `INTUIT *QBOOKS` and
`INTUIT *MAILCHIMP`, `UBER *TRIP` and `UBER *EATS`, three fuel stations, or two
customers paying the same retainer, one by ACH and one by card through a
processor.

### The generator

`src/plugin/ledger.py` makes a case from its number alone. Every draw comes
from SHA-256 of `ledger-reconcile:<case>` in counter mode (never Python's
`hash()` or the `random` module), so a case is the same on every machine and
Python version. `GENERATOR_VERSION = 1` names it; the answer key and every
receipt carry it, the verifier refuses any other, and
`tests/test_generator.py` pins the SHA-256 of the first 50 cases, so a changed
generator must change its version.

A case is one month (case 0 is January 2025; the months cycle over two years)
of a print and design studio with 12 to 16 bank lines: the two tie groups,
one split (a customer paying two invoices with one ACH payment, one store
receipt booked in two lines, or one payout of two card payments), Gusto
payroll, a cleared check, at least one processor payout net of its fee,
card purchases with lags of 0 to 3 days, sometimes an ACH credit or a mobile
check deposit, one or two bank lines the books lack (the bank's fee, interest,
an insurance autopay or tax payment nobody booked) and one or two entries the
bank lacks (a check not yet cleared, a deposit in transit, a charge posted
next month). Outside the tie groups every book amount is unique in its case
and every counterparty appears once.

Lines and entries are shown in date order and their ids are a drawn
permutation of `b01…` and `e01…`, so neither place nor id says anything about
the matching. No tool the model calls shows a counterparty key, the matching
or the seed.

### Interchangeable items

About a third of the cases hold a twin: two identical charges at one merchant
on one day, booked as two entries on one day. Either pairing is equally right.
The verifier therefore compares meaning, not ids: each item is keyed by
(date, amount, counterparty), and the score compares multisets of keyed pairs,
so every pairing of interchangeable items scores the same.
`tests/test_generator.py` checks, for all 1,000 cases, that a careful reader
(matching only what the texts allow and the rules permit, and leaving nothing
matchable unmatched) reaches exactly the truth up to such swaps, and
`tests/test_verifier.py` checks that a swapped twin scores 1.0 while a swapped
tie group does not.

### Run state and stale receipts

A plugin process is one run with a fresh 16-hex-digit token. Its saves go to
`ledger-reconcile/<run>/case-<n>.json` in the workspace (a later save in the
same run replaces the file), holding the run, the case, the generator version,
the SHA-256 of the case data the tools showed, when it was saved (UTC, to the
millisecond) and the sorted reconciliation. The summary carries the receipt's
path and the SHA-256 of its canonical JSON.

The answer key is pinned before the agent starts, in a scratch copy of the
workspace, and records when it was pinned and which runs' folders were already
there. A receipt passes only if its run is none of those and it was saved no
earlier than the key: a right answer saved by an earlier task in the same chat
workspace, a receipt copied into another run's folder, a hand-edited receipt,
or a summary from an earlier save of the same run (its digest no longer
matches the file) are all refused.

### What the verifier checks

`verifier/task.py` checks, in order; any failure among the first 13 scores 0:

| Id | Constraint |
|---|---|
| `key-case` | The answer key is for the task's case |
| `key-generator` | The answer key comes from the pinned generator version |
| `key-data` | The key holds the whole case (12 to 16 bank lines, ids each once, dates in the month in order, the fee rules, every item's counterparty) and its case digest matches it |
| `key-matching` | The key's matching uses every id once, obeys the rules, has exactly one split and leaves at least one item unmatched on each side |
| `key-clock` | The key names when it was pinned and the runs already in the workspace |
| `output-case` | The output answers the task's case |
| `receipt-path` | The output names this case's receipt, `ledger-reconcile/<run>/case-<case>.json` |
| `receipt-read` | The receipt is in the workspace and is a ledger-reconcile receipt |
| `this-run` | The receipt was saved by this task's run, after its key was pinned |
| `receipt-case` | The receipt is for this case, generator version and case data |
| `digest-matches` | The output's digest is the receipt's |
| `counts-match` | The output's counts are the receipt's |
| `receipt-rules` | The saved reconciliation obeys every rule |
| `matches-right` | Every bank line is matched to the entries it pays (interchangeable items count as one) |
| `unmatched-right` | Exactly the items with no counterpart are unmatched |

The verdict is valid only when every constraint holds. The score is the F1 of
the matched (bank line, entry) pairs, a split counting as two pairs, times the
Jaccard similarity of the unmatched items. Leaving everything unmatched scores
0; the oracle scores 1.0 on every case. A rule baseline that never reads a
descriptor (each bank line, in date order, takes the unused entry the rules
allow with the closest date) keeps every rule yet scores about 0.81 on
average and is exactly right on about 1 case in 6; picking among the allowed
entries at random does no better (`tests/test_baselines.py`). A verifier that
only checked the rules would give that baseline full marks, one that compared
ids would fail a right answer with its twins swapped, and per-item accuracy
would give leaving everything unmatched credit.

The tool checks (`verifier/statement.py`, `verifier/save.py`, `verifier/pin.py`)
refuse a case out of range, a shown month that is not the case's whole month
in order with the real fee rules, a save summary that does not name a receipt
holding exactly what was asked with its digest and counts, and an answer key
that breaks any key constraint.

### Limits

- The data is generated, not real bank exports: descriptors follow the forms
  US banks show (`AMZN MKTP US*`, `SQ *`, `TST*`, `DNH*GODADDY`, `VZWRLSS*APOCC
  VISB`) but come from a fixed catalog of about forty merchants, eight
  customers and three processors, so a model that has seen many cases could
  learn the catalog.
- A payout descriptor names only its processor, and a mobile deposit no one:
  those are matched by amount after the fee, which the generator keeps
  unique in its case.
- Each run leaves one small folder in the workspace; nothing prunes old ones.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no network), tools, the reconcile-month task
├── contract.py      # typed inputs and outputs: CaseInput, StatementOutput, BooksOutput, SaveInput, ReceiptOutput, PinOutput
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # the MCP server (__main__.py), the tools (tools.py), the rules and receipts (reconcile.py), the generator (ledger.py)
├── tests/           # generator, tools, rules agreement, verifier, baselines (agents.py), server
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page: product.yaml and icon.svg
└── verifier/        # deterministic checks: task.py (the task), statement.py, save.py and pin.py (the tools), rules.py, checks.py
```

`verifier/rules.py` restates the plugin's fixed rules (the generator version,
the case months, the fee rules, the rule checks, the digests and the receipt
format) because the verifier may not import the plugin's own code;
`tests/test_rules.py` checks that both copies agree.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

Publishing checks every plugin rule: push the plugin to a public GitHub
repository and submit its URL on RUSH Lab's Marketplace.
