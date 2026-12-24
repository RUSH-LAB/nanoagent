# GapMap Concept Clusters

A NanoAgent plugin (spec `nanoagent.plugin/v0001`), with the structure of
`gapmap-concept-normalize`. GapMap finds pairs of research concepts that are
semantically similar. In this plugin's task, `cluster-concepts`, the agent groups
a graph's concepts into **clusters**. Two concepts share a cluster when a chain of
similarity edges, each scoring at least the threshold, links them. Clustering is
transitive: if A~B and B~C, then A, B and C form one cluster even when A and C
are not directly similar. The scores come with the data, so the task never
computes embeddings or uses LSH. Every rule is deterministic, so each input has
exactly one correct output, and the verifier recomputes it from the raw graph.

The plugin id is prefixed with `gapmap-` to avoid collisions on the marketplace.

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_graph` | A dataset's graph exactly as stored: `concepts` (normalized, unique, sorted) and `edges` `{a, b, score}`, sorted by `(a, b, score)` | `src/plugin/get_graph.py` |
| `pin_clusters` | The answer key, hidden from the agent: the graph's concepts and edges, the dataset and threshold, and the `ClusterOutput` the rules give. It refuses an invalid graph or a threshold outside 0 to 100 | `src/plugin/pin_clusters.py` |

Each NanoAgent tool call costs about 15 s of sandbox overhead, so the agent
gets one tool instead of separate concept and edge tools. No tool filters edges or
computes clusters for the agent; otherwise the task would be trivial. The data is
bundled, so the plugin reads no network. Its tools never write, though the
manifest grants the standard `write: [workspace]`.

### Task

| Task | Input | Runner |
|---|---|---|
| `cluster-concepts` | `dataset` (`small`, `standard` or `edge-cases`) and `threshold` (an int from 0 to 100, inclusive) | `agent`, with `get_graph`; reference `pin_clusters` |

The agent makes two calls: `get_graph`, then `submit` with
`{dataset, threshold, clusters}`. Each cluster is `{name, members}`. Every
concept is in exactly one cluster, singletons included.

### The rules

The manifest's `instructions` restate these rules:

- **R1** An edge is kept if `score >= threshold` (inclusive).
- **R2** A self-loop (`a == b`) is ignored, whatever its score.
- **R3** A pair listed more than once, in either direction, is linked if any of its listings is kept.
- **R4** Clusters are the connected components under the kept edges. A concept with no kept edge is a cluster of
  its own. Every concept is in exactly one cluster.
- **R5** Members are sorted ascending in Python string order. The name is the first member.
- **R6** Clusters are sorted by name.

`src/plugin/rules.py` implements the rules with union-find, in standard-library
code with no file I/O. `verifier/rules.py` is a byte-for-byte copy, and a test
enforces it. `tests/oracle.py` is a second, independent implementation using
breadth-first search. The answer key must agree with it on every dataset at
thresholds 0, 70, 85 and 100, and the rules must agree with it at every
threshold from 0 to 100.

### Datasets

Each dataset is `src/plugin/data/<dataset>/graph.json`, holding
`{concepts, edges}`. `src/plugin/datasets.py` loads it and raises an error for:
- a malformed file;
- a concept that is not normalized (`[a-z0-9 ]`, single spaces, no leading or
  trailing space), is repeated, or is out of order;
- an edge naming an unknown concept;
- a score that is not an integer from 0 to 100;
- edges out of `(a, b, score)` order.

Each graph has **at most 16 concepts and 20 edges**, and a test enforces the
limit. The agent works out the clusters in its reasoning, and the hosted model
caps each reply at about 2,000 tokens. In `gapmap-concept-normalize`, inputs
much larger than that ran out of tokens before the agent could submit.

| Dataset | Concepts | Edges | Clusters at 0 / 70 / 85 / 100 | Contents |
|---|---|---|---|---|
| `small` | 10 | 12 | 2 / 3 / 5 / 9 | Two simple neighbourhoods, vision (`cnn`, `object detection`, …) and sequence models (`rnn`, `lstm`, …) |
| `standard` | 16 | 20 | 1 / 5 / 8 / 16 | Realistic NLP concepts (`dense retrieval`, `rlhf`, `in context learning`, …), with two pairs listed in both directions (`bert`–`sentence embedding`, `instruction tuning`–`rlhf`) and a self-loop on `summarization` |
| `edge-cases` | 16 | 14 | 5 / 7 / 10 / 15 | Every boundary case below |

Where each boundary case lives in `edge-cases`:

| Case | Concept or edge |
|---|---|
| A concept with no edge at all, a singleton even at threshold 0 | `ontology` |
| A score exactly at a tested threshold, and one just below it | `transformer`–`seq2seq` 85 and `bert`–`transformer` 84; `fasttext`–`glove` 70 and `elmo`–`fasttext` 69 |
| A high-scoring self-loop on an otherwise isolated concept, which stays a singleton | `tokenization`–`tokenization` 100 |
| A pair listed in both directions with different scores, only one listing kept | `bert`–`roberta` 60 and `roberta`–`bert` 90 (at 85 and 70, only the 90 is kept) |
| A chain A–B–C with no high-scoring A–C edge | `gpt 35`–`gpt 4` 88, `gpt 4`–`gpt 4o` 86, `gpt 35`–`gpt 4o` 40 |
| A cluster whose smallest member is not the first concept in its edges | `seq2seq`–`attention` 90 lists `seq2seq` first; the cluster at 85 is named `attention` |
| String order differs from numeric intuition | `gpt 35` < `gpt 4`; `llama 13b` < `llama 7b`, so `llama 7b`–`llama 13b` 100 makes the cluster `llama 13b` |
| Threshold 0 joins everything connected | `gpt 4o`–`llama 7b` 0 joins the GPT and LLaMA clusters only at 0 |
| Threshold 100 keeps only perfect scores | `llama 7b`–`llama 13b` 100 is the only pair kept at 100 |

`tests/test_verifier.py` holds the hand-worked answer for `edge-cases` at
each tested threshold.

### Verifier

`verifier/task.py` judges the submission against 6 constraints, in order. Each
entry of `details.constraints` is `{id, constraint, ok, expected, actual,
message}`. `ok` is `true` (holds), `false` (fails) or `null` (not checked, because a
check it needs failed).

| # | id | What it checks | Example failure message |
|---|---|---|---|
| 1 | `answer-key` | The answer key pinned this task's dataset and threshold, a well-formed graph, and an expected output equal to the rules applied to it | No answer key: pin_clusters never pinned the graph. |
| 2 | `task-input` | A known dataset and an int threshold from 0 to 100, with a bool refused | threshold must be an integer from 0 to 100, not 101 |
| 3 | `echo` | `dataset` and `threshold` are the task's | The output says threshold 70: copy dataset and threshold from the task |
| 4 | `form` | Members known, sorted, unique and non-empty; each name is the first member; clusters sorted by name with no repeated name | cluster 'llama 7b' is not named by its first member, 'llama 13b' |
| 5 | `partition` | Every concept in exactly one cluster | concept 'bert' is in 2 clusters: 'attention', 'bert' |
| 6 | `clusters-exact` | Each concept's submitted cluster has the same member set as its expected cluster | 3 of 16 concepts are in the wrong cluster: gpt 35: expected [gpt 35, gpt 4, gpt 4o], submitted [gpt 35, gpt 4] + [gpt 4o] |

How it is scored:

- **Valid** only when all 6 hold; the score is then 1.0.
- **Score 0** when any of 1 to 5 fails.
- **Otherwise** the score is the share of concepts in the right cluster. Two
  clusters wrongly merged, or one wrongly split, costs every member of the
  clusters involved. The message names up to 5 wrong clusters, each with its
  expected and submitted member sets.
- `details` also carries `matched`, `concepts` and `mismatches`, which lists every
  wrong cluster.

The verifier never trusts the expected output inside the pin. It recomputes the
clusters from the pinned graph, and the answer key fails if the two disagree.
`verify_input` checks the task input (`pin_clusters`'s input) and `get_graph`'s
input. `verify_output` checks the shape of `get_graph`'s output, and checks the
whole answer key, recomputed, for `pin_clusters`.

## Limitations

- **Scores are given, not computed.** The task tests clustering only. Each
  graph's similarity scores are fixed in the data, and nothing here embeds
  concepts or runs LSH. The clusters are only as good as those scores.
- **The scale is integers from 0 to 100.** Integer scores make the inclusive
  threshold exact, with no floating-point surprises at `score == threshold`. The
  cost is that two similarities differing by less than 0.01 on a 0-to-1 scale
  cannot be told apart.
- **Graphs are small.** The agent clusters by hand within an output cap of about
  2,000 tokens, so each graph has at most 16 concepts and 20 edges. Real GapMap
  graphs are far larger and need code, not an agent's reasoning.
- **Transitive chaining merges concepts that are not directly similar, by design.**
  In `standard` at threshold 70, a chain through `sentence embedding` and
  `dense retrieval` puts `bert` and `retrieval augmented generation` in one
  cluster, though no edge joins them. At threshold 0, the whole graph is one
  cluster.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no hosts; the workspace), tools, the task and its instructions
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml   # the graphs ship as package data
├── uv.lock
├── .gitignore
├── .env             # needed environment variable names (none here)
├── src/plugin/      # the MCP server (__main__.py); one module per tool (get_graph.py, pin_clusters.py), each
│                    #   (input, workspace) -> output; the rules (rules.py); the bundled graphs (data/) and
│                    #   their loading and checks (datasets.py)
├── tests/           # the verdict (test_verifier.py), the rules, the tools and server, an independent BFS oracle
├── ui/              # renderers.js exports {}, so every output is drawn from its JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: one module per tool, the task's 6 constraints in task.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```
