# Context Budget Packer

A `nanoagent.plugin/v0001` plugin with the structure of NanoAgent's reference
plugin, [arxiv-source](https://github.com/zeyuyang8/arxiv-source). Its task,
`pack-briefing`, gives an agent a bundled set of candidate news snippets, each
with a size in tokens and an editor's importance, and a token budget. The agent
must choose the snippets that fit the budget and are worth the most together:
a 0/1 knapsack with 8 to 10 items. The answer key pins the snippets and the
best reachable importance, and a rule-based verifier recomputes it by trying
every selection: any selection that reaches it within the budget passes, so
there is no single stored answer to match. Nothing leaves the machine: the data
is bundled and the plugin declares no network host.

## Tools

| Tool | Does | Code |
|---|---|---|
| `pin_packing` | The answer key. Pins the briefing's snippets (with their sha256), the most importance any selection within the budget reaches, the fewest tokens such a selection holds, and one such selection | `src/plugin/budget.py`, `src/plugin/rules.py` |
| `list_snippets` | The briefing's snippets with their importance and tokens, in id order. Writes a receipt of the briefing it read to `budget/<briefing>.json` | `src/plugin/budget.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `pack-briefing` | Chooses the snippets within the budget worth the most and submits their ids and totals | `agent`, with `list_snippets`; reference `pin_packing` |
| `list-snippets` | Lists a briefing's candidates so a person can see what the packer chooses from | `tool` (`list_snippets`) |

## The task

Before the agent starts, NanoAgent runs `pin_packing` with the task input in
a scratch workspace the agent never sees, and pins its output. The agent then
has `list_snippets` and `submit`, and two steps: `list_snippets` once with the
task's briefing, then `submit`.

The tool sizes; the agent packs. From each snippet's `tokens` and
`importance`, the agent chooses a set whose tokens add up to at most the
budget and whose importance adds up to the most any set within the budget can
reach, and submits the ids in id order with the two sums.

## Ground truth

The ground truth is the pinned briefing, never a stored answer. The rules in
`src/plugin/rules.py` (`verifier/rules.py` is a byte-for-byte copy, enforced
by a test) define everything the verifier re-derives:

- A snippet's **tokens** are its whitespace-separated words.
- The **best** selection is found by trying every subset (at most 12 snippets,
  4096 subsets): the most importance, then the fewest tokens, then the first
  id list in sorted order. Only the importance matters to the verdict; the
  rest names one best selection for the message.
- Each bundled briefing's canonical-JSON sha256 is recorded in the rules, so
  a pinned or received briefing that is not the bundled one is refused.
- **This run's receipt.** The answer key records when it was pinned and
  `list_snippets` records when it wrote its receipt, both UTC times; a
  receipt written before the answer key was pinned is an earlier run's and
  fails `agent-read`.

The three briefings (`src/plugin/data.py`) are fictional and built so that
the greedy choices are not always the best: in `morning-brief` within 60
tokens, the most important snippet (`s01`, 31 tokens) is not in the best set
(importance 22 against the 18 of most-important-first), and within 80 tokens
neither most-important-first (25) nor best-per-token-first (26) reaches the
best (28). In `late-night` within 45 tokens two different selections are
best, and either passes.

## Constraints

`verifier/task.py` judges the submission against 8 constraints, in order.
Every entry of the verdict's `details.constraints` has the keys
`{id, constraint, ok, expected, actual, message}`; `ok` is `true`, `false`, or
`null` when a check it needs did not hold.

| # | id | What it checks |
|---|---|---|
| 1 | `answer-key` | The answer key is pinned for this task's briefing and budget |
| 2 | `answer-key-data` | The pinned snippets are the bundled briefing (sha256) and the pinned best follows the rules on them |
| 3 | `task-echo` | The submission names the task's briefing and budget |
| 4 | `agent-read` | `list_snippets` was called in this run for this briefing: its receipt holds the pinned briefing and was written after the answer key was pinned |
| 5 | `well-formed` | Every selected id is in the briefing, none twice, in id order |
| 6 | `within-budget` | The selected snippets' tokens add up to at most the budget |
| 7 | `totals-consistent` | `total_tokens` and `total_importance` are the selected snippets' sums |
| 8 | `optimal` | No selection within the budget is worth more (the message names one that is) |

Valid only when all 8 hold, with score 1.0. Any failure among 1 to 4 scores
0; a malformed or over-budget selection scores 0; otherwise the score is the
importance the selection reaches divided by the best, at most 0.99. Every
tool call is checked as well: `verify_input` refuses a budget out of range,
and `verify_output` holds `list_snippets` to its own receipt and the answer
key to the rules applied to the pinned snippets.

## Limitations

- **Fixed briefings.** Only the three bundled briefings can be judged; a set
  the person pastes would need a hash the verifier knows.
- **The receipt is tied to the run by the clock, not by a run id.** A receipt
  written before the answer key was pinned is refused, so a receipt an earlier
  task left in the workspace no longer passes; two runs of the same briefing
  in the same second could still share one. A host-given run id would close
  that.
- **The plan is guidance.** The verdict judges the submission and the receipt,
  not how many tool calls were made.
- **Words, not model tokens.** A snippet's size is its word count, so the
  budget is a stand-in for a real tokenizer's count.
- **Small sets.** At most 12 snippets, so every subset can be tried; a larger
  set would need the verifier to use dynamic programming instead.

## Layout

```text
.
├── nanoagent.yaml   # manifest (a slimconfig ManifestConfig): id, runtime, permissions (no hosts), tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable NAMEs this plugin needs (none)
├── src/plugin/      # the MCP server (__main__.py), the tools (budget.py), the rules (rules.py) and the briefings (data.py)
├── tests/           # the rules, the tools, the data's hashes, and the verifier on gold, broken, malformed and boundary runs
├── ui/              # how the page draws the outputs: renderers.js and renderers.css (the schema drawing)
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: one module per tool, the task's 8 constraints in task.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`.
`list_snippets` writes its receipt there, under `budget/`, so a run that went
wrong can be read back. Run the tool task from NanoAgent with a config naming
`task: list-snippets` and a JSON file `{"briefing": "morning-brief"}` as its
`arguments`; run the agent task with `nanoagent plugin agent` and a JSON file
such as `{"briefing": "morning-brief", "budget_tokens": 60}`.
