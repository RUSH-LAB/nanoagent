# Duplicate Question Triage

A `nanoagent.plugin/v0001` plugin. A model reads six new questions from a
statistics Q&A forum, each with five existing questions, and decides which
existing question each new one duplicates, or that none does. A deterministic
verifier grades the decisions against the forum's own duplicate links, which the
model never sees.

## Tools

| Tool | Does | Code |
|---|---|---|
| `read_batch` | Shows a batch's 6 new questions and, for each, 5 candidate questions: titles, the first 400 characters of each body, and how many words each candidate shares with the new question | `src/plugin/triage.py` |
| `pin_answers` | Reads the batch's answer key from the bundled snapshot, after checking its pinned SHA-256; the task's reference, run out of the model's sight | `src/plugin/triage.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `triage-batch` | Decides, for each of a batch's 6 new questions, which of its 5 candidates it duplicates, or none | `decide`, with `read_batch`; reference `pin_answers` |

The input is a batch number from 0 to 149. The output is the batch number and
one choice per new question, `q1` to `q6`, each `c1` to `c5` or `none`, in
three pairs (`q1_q2`, `q3_q4`, `q5_q6`). With the `decide` runner the model
writes no value of its own: it chooses the next step and the six choices, and
NanoAgent copies the batch number, the only integer in `read_batch`'s output,
so a submitted answer cannot carry a made-up value. The decide runner asks each
pair in a request of its own, so a whole task takes five model requests (of the
six RUSH Lab allows). In version 0.1.0 all six choices were asked in one
request, and the deployed model often spent its whole 2,048-token reply
comparing candidates before it could answer.

`read_batch` shows no post ids, dates, scores, authors or links: an original is
always older than its duplicate and usually better known, so any of those would
give it away. Links in a body that point to another question are replaced by
`[link]`, and the verifier refuses a shown text that still holds one.

### Data

The questions come from the **Stack Exchange data dump** of
**stats.stackexchange.com** (Cross Validated), as published on archive.org
(`https://archive.org/download/stackexchange/stats.stackexchange.com.7z`, dated
2024-04-06, SHA-256
`09e73827b20d9161ee3ff3d898dffe0cd9f12c9b79ceaa5d5fea50480ba5c2de`). Stack
Exchange content is licensed **CC BY-SA** (versions 2.5, 3.0 and 4.0, as each
post states). The plugin bundles a small derived snapshot,
`src/plugin/snapshot.json.gz` (0.99 MB): 5,191 questions, each with its title
in full, an **excerpt** of its body (HTML removed, links to other questions
replaced by `[link]`, the first 400 characters), its license version, its
author with a link to the author's profile, and its address
`https://stats.stackexchange.com/q/<id>`. The snapshot's SHA-256 is pinned
(`810a82bef56a4712ee8157f9a2059b2afce37a798b2f4cd376939e511556f9f9`), so a
changed file stops the plugin instead of silently changing the task. This
snapshot is itself shared under CC BY-SA 4.0.

The answers are the site's own: a new question that its community closed as a
duplicate of an older one (a `PostLinks` row with `LinkTypeId` 3), both still
in the dump. Of 7,205 such pairs, 900 make up the 150 batches.

Each new question gets five candidates, in the order of the SHA-256 of their
post ids. For 4 of the 6 questions in every batch the original is one of them;
for the other 2 it is left out and the right answer is `none`. No slot is the
right answer for more than 2 questions of a batch. The four other candidates
(five for a `none` question) are hard negatives found by **MinHash and banded
LSH** over all 213,761 questions on the site: word shingles of title and body,
128 hash functions `(a x + b) mod 4294967311` seeded by SHA-256, 64 bands of 2
rows. They are drawn from the question's 1,000 nearest LSH neighbours, so they
share its topic, and are picked to share as many words with it as real
duplicates share with their originals, so word overlap does not tell the
original apart. A negative is never in the question's or its original's
duplicate group, never linked to either as duplicate or related, never asked
by the same author and never a near copy. The build script is kept outside the
plugin; the snapshot records every parameter.

### What the verifier checks

`verifier/triage.py` checks, in order; any failure among the first seven scores 0:

| Id | Constraint |
|---|---|
| `key-batch` | The answer key is for the task's batch |
| `key-source` | The answer key was read from the pinned snapshot |
| `key-questions` | The answer key has 6 distinct questions, q1 to q6, in the order of their SHA-256 |
| `key-candidates` | Every question has 5 distinct candidates, other than itself, in the order of their SHA-256 |
| `key-answers` | Every answer is the slot of the question's original, or none when the original is not a candidate |
| `key-composition` | The batch has exactly 2 none answers and no slot right for more than 2 questions |
| `output-batch` | The output answers the task's batch |
| `q1-right` … `q6-right` | Question q*n* names its duplicate, or none when no candidate duplicates it |

The verdict is valid only when all six questions are right. The score is
chance-corrected accuracy, max(0, (accuracy − *c*) / (1 − *c*)), where *c* is
the accuracy of the best constant answer; the fixed composition makes *c* = 2/6
in every batch. So 6, 5, 4 and 3 right score 1, 0.75, 0.5 and 0.25, and
answering `none` everywhere, any one slot everywhere, every answer turned
around, or at random scores about 0. Plain accuracy would give `none`
everywhere 1/3.

The tool checks (`verifier/batch.py`, `verifier/pin.py`) refuse a batch number
out of range, a shown batch that is not q1 to q6 with c1 to c5 each in order, an
excerpt over 400 characters, a shown link to a question, a
`word_overlap_hint` that does not match the two texts, and an answer key that
breaks any of the key constraints above.

### Baselines

On all 150 batches, the best rule that picks the candidate with the highest
word overlap when it is at least a threshold, and none otherwise, scores
0.057 (threshold 0.20, plain accuracy 0.33). Always the highest, the lowest or
the middle overlap scores 0.005, 0.005 and 0.022.

### Limits

- Duplicate links are made by the site's users and moderators, not checked by
  this plugin. Some links are disputable, and some real duplicates were never
  linked, so a negative can occasionally be a duplicate nobody marked.
- Many originals are broad, canonical questions that a specific new question
  was folded into; the instructions count those as duplicates, as the site
  does.
- The model sees at most 400 characters of each body, so a pair whose deciding
  detail is further down can be harder than its label suggests.
- One site only: statistics and machine learning questions, many with formulas.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no network), tools, the triage-batch task
├── contract.py      # typed inputs and outputs: BatchInput, BatchOutput, PinOutput, TriageOutput
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # the MCP server (__main__.py), the tools (triage.py), the snapshot and its batches (snapshot.py, snapshot.json.gz)
├── tests/           # a made-up snapshot in the bundled file's format; test_snapshot.py and the bundled tests read the real one
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page: product.yaml and icon.svg
└── verifier/        # deterministic checks: triage.py (the task), batch.py and pin.py (the tools), rules.py
```

`verifier/rules.py` restates the plugin's fixed rules (the pinned hash, the
number of batches, the batch composition, the hash order and the word overlap)
because the verifier may not import the plugin's own code;
`tests/test_rules.py` checks that both copies agree.

## Develop and run

```bash
uv sync --extra dev
uv run pytest                              # offline; includes the real bundled snapshot
uv run pytest -m bundled                   # only the tests on the real snapshot
uv run ruff check .
```

Publishing checks every plugin rule: push the plugin to a public GitHub
repository and submit its URL on RUSH Lab's Marketplace.
