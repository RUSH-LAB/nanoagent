# Arena Elo Board

A `nanoagent.plugin/v0001` plugin that asks an agent to turn a Chatbot
Arena-style battle log into an Elo leaderboard, and checks every row by
replaying the log on its own.

## Tools

| Tool | Does | Code |
|---|---|---|
| `read_battles` | Reads a case's battle log in the order the battles happened, with its initial rating and K factor | `src/plugin/battles.py` |
| `apply_battle` | Applies one battle's Elo update to two ratings, given who won, and returns both new ratings and A's expected score | `src/plugin/apply.py` |
| `battle_record` | Reads a case's battle log: the `rank-arena` task's reference, which the agent never sees | `src/plugin/battles.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `rank-arena` | Replays a case's battle log with Elo and gives the leaderboard | `agent`, with `read_battles` and `apply_battle`; reference `battle_record` |

The task's input is a case number, 1 to 6. Each case's log is written out in
`src/plugin/cases.py`, and each is there to test one thing:

| Case | Initial, K | Records | Tests |
|---|---|---|---|
| 1 | 1000, 32 | 8 | a small clean log: wins and losses only |
| 2 | 1200, 24 | 10 | ties and ties (bothbad), with a K factor and initial rating of its own |
| 3 | 1000, 32 | 12 | records to skip: a model against itself, unknown votes, and a battle_id logged twice |
| 4 | 1000, 32 | 8 | case 1's battles in another order, which gives other ratings |
| 5 | 1000, 32 | 5 | models whose ratings are exactly equal, ranked by name |
| 6 | 1500, 16 | 42 | a longer log: 8 models, a duplicate and a self-play record |

The agent skips a record whose battle_id came earlier, whose two models are
the same, or whose vote is not `model_a`, `model_b`, `tie` or
`tie (bothbad)`. It calls `apply_battle` for each valid battle in log order,
keeping every model's current rating itself, counts wins, losses and ties,
and ranks the models by rating, equal ratings by name. The tool does the
arithmetic; the agent decides which records count, which ratings go into
each update, and the order.

## Layout

```text
.
├── nanoagent.yaml   # manifest (a slimconfig ManifestConfig): id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable NAMEs this plugin needs (none)
├── src/plugin/      # the MCP server (__main__.py, its IMPLEMENTATIONS), the tools, elo.py and the cases
├── tests/           # test_verifier.py, test_elo.py, and answers.py: right and wrong leaderboards
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package, with its own replay (verifier/elo.py)
```

`verifier/` imports only the standard library and `contract`. For the task it
takes the pinned `battle_record` output and replays the log with its own code
(`verifier/elo.py`): it skips records by the same rules, updates ratings in
log order with the same arithmetic as `apply_battle`, and ranks by rating
then name. It then compares the submitted leaderboard row by row: rank,
model, wins, losses, ties and battles exactly, and rating within 1e-6. The
expected score holds a power of 10, so ratings are floats that cannot be
compared exactly; an agent that copies `apply_battle`'s numbers matches to the
last bit, and one battle out of order or a wrong K moves a rating by far more
than 1e-6. The skipped battle_ids must match exactly, in log order. The
message names the first wrong row and field, and the score is the share of
rows that are right, the skipped list counting as one more. For each tool call
it checks the case number, that the log is usable, and that an update is the
Elo formula's.

`tests/test_elo.py` checks that the verifier's replay equals, to the last
bit, a replay through `apply_battle` that follows the instructions, on 300
random logs with junk votes, self-play and repeated battle_ids.
`tests/test_verifier.py` checks the verifier approves each case's right
leaderboard and, for every case, refuses each of 16 wrong ways to build it
exactly when it changes the leaderboard: a default K or initial rating, the
log sorted by battle_id, a repeated battle_id played twice or at its last
record, self-play played, unknown votes or ties miscounted, `tie (bothbad)`
skipped, every update taken from the starting ratings, ranking by wins,
equal ratings in reverse name order, models of skipped records listed,
ratings rounded, a missing row, and an empty skipped list. Each of the 16
changes the leaderboard in at least one case.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`;
this plugin writes nothing.
