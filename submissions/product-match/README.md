# Product Match

A `nanoagent.plugin/v0001` plugin. A model reads ten pairs of product offers from
different web shops and decides which pairs sell the same product. A deterministic
verifier grades the decision against a hand-checked gold standard that the model
never sees.

## Tools

| Tool | Does | Code |
|---|---|---|
| `read_pairs` | Shows a batch's 10 offer pairs: both offers' title, brand, price, the first 300 characters of their descriptions, and how much the two titles overlap | `src/plugin/pairs.py` |
| `pin_pairs` | Reads the batch's answer key from the gold standard file, after checking its pinned SHA-256; the task's reference, run out of the model's sight | `src/plugin/pairs.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `match-pairs` | Decides which of a batch's 10 pairs are the same product | `decide`, with `read_pairs`; reference `pin_pairs` |

The input is a batch number from 0 to 389. The output is the batch number and
the slots (`p01` to `p10`) of the pairs that are the same product, in three
groups (`p01_p04`, `p05_p07`, `p08_p10`). With the `decide` runner the model
writes no value of its own: it chooses the next step and the sets of slots, and
NanoAgent copies the batch number, so a submitted answer cannot carry a made-up
value. The decide runner asks each group in a request of its own, so a task
takes five model requests (of the six RUSH Lab allows). In version 0.1.0 all
ten pairs were one request, and the deployed model, whose thinking counts toward
its 2,048-token reply, often ran out before answering.

### Data

The pairs come from the **WDC Training Dataset and Gold Standard for
Large-Scale Product Matching, version 2** (A. Primpeli, R. Peeters and
C. Bizer, *The WDC training dataset and gold standard for large-scale product
matching*, WWW 2019 Companion), published by the Web Data Commons project at
the University of Mannheim:
http://webdatacommons.org/largescaleproductcorpus/v2/. Its 4,398 pairs of
offers were each reviewed by hand and labelled same product or not.

This repository does not ship the data. The tools download the gold standard
file (`v2_nonnorm/goldstandards/all_gs.json.gz`, 2.7 MB) from
`data.dws.informatik.uni-mannheim.de` the first time a plugin process needs it
(or, if Mannheim cannot be reached in three tries, the Internet Archive's copy
of the same file, captured 2022-07-12),
and refuse to run if its SHA-256 is not the pinned
`4adf972cc973e7ce12ab819a682b66f98708e29fa4a088aca11726a0cbd65c1b`.

Batches are fixed by the data alone. Same-product and different-product pairs
are each ordered by the SHA-256 of their pair id; batch *k* takes the next
2 + *k* mod 3 same-product pairs and the next 8 − *k* mod 3 different ones, so
every batch holds 10 distinct pairs and 2 to 4 matches, and no pair appears in
two batches. The 390 batches use 3,900 of the 4,398 pairs.

### What the verifier checks

`verifier/match.py` checks, in order; any failure among the first six scores 0:

| Id | Constraint |
|---|---|
| `key-batch` | The answer key is for the task's batch |
| `key-source` | The answer key was read from the pinned gold standard file |
| `key-slots` | The answer key has one entry per slot, p01 to p10, in order |
| `key-pairs` | The answer key names 10 distinct gold standard pairs |
| `key-matches` | The batch holds 2 + batch mod 3 same-product pairs |
| `same-batch` | The output answers the task's batch |
| `matches-found` | Every same-product pair is marked same |
| `no-false-matches` | No different-product pair is marked same |

The verdict is valid only when every constraint holds. The score is Youden's
J, the share of same-product pairs found plus the share of different-product
pairs left out, minus 1, floored at 0. Marking no pair, every pair, or pairs at
random scores 0 in expectation, so only telling pairs apart earns credit.
Plain accuracy would give an agent that marks nothing 0.6 to 0.8.

The tool checks (`verifier/pairs.py`, `verifier/pin.py`) refuse a batch number
out of range, a shown batch that is not exactly p01 to p10 in order, a
`title_overlap` that does not match the two titles, and an answer key that
breaks any of the key constraints above.

### Limits

- The gold standard's labels are hand-checked but not perfect, and some
  pairs are hard even for people (one model number apart, or an offer whose
  title names a bundle). A run can lose credit on a label a reader would
  dispute.
- The plugin needs `data.dws.informatik.uni-mannheim.de` to be reachable. If
  the file moves or changes, the tools stop with an error rather than serve
  different data.
- The model sees at most 300 characters of each description, so a pair whose
  deciding detail is further down can be harder than its label suggests.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (one network host), tools, the match-pairs task
├── contract.py      # typed inputs and outputs: BatchInput, PairsOutput, PinOutput, MatchOutput
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # the MCP server (__main__.py), the tools (pairs.py), the data and batches (wdc.py)
├── tests/           # offline tests on a made-up file in the gold standard's format; test_network.py downloads
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page: product.yaml and icon.svg
└── verifier/        # deterministic checks: match.py (the task), pairs.py and pin.py (the tools), rules.py
```

`verifier/rules.py` restates the plugin's fixed rules (the pinned hash, the
number of batches, the batch shape and the title overlap) because the verifier
may not import the plugin's own code; `tests/test_rules.py` checks that both
copies agree.

## Develop and run

```bash
uv sync --extra dev
uv run pytest                              # offline
NANOAGENT_NETWORK=1 uv run pytest tests/test_network.py   # downloads the real file
uv run ruff check .
```

Publishing checks every plugin rule: push the plugin to a public GitHub
repository and submit its URL on RUSH Lab's Marketplace.
