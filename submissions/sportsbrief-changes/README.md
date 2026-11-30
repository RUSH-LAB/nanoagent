# Changes Since Last Visit

A `nanoagent.plugin/v0001` plugin with the structure of NanoAgent's reference
plugin, [arxiv-source](https://github.com/zeyuyang8/arxiv-source). Its task,
`brief-changes`, gives an agent a bundled event feed of a fictional league, the
teams a person follows and the UTC time of their last visit. The agent must
brief them on what changed since: each followed game's final score (the latest,
when a score was corrected), each followed game still postponed or rescheduled,
and each followed player's latest availability. The answer key pins the whole
feed, and a rule-based verifier rebuilds the brief from it: 11 constraints,
every one of which must hold. Nothing leaves the machine: the data is bundled
and the plugin declares no network host.

## Tools

| Tool | Does | Code |
|---|---|---|
| `pin_changes` | The answer key. Pins every event of the feed (with the feed's sha256) and the brief the rules give for the followed teams after the visit | `src/plugin/changes.py`, `src/plugin/rules.py` |
| `list_events` | Every event published strictly after a UTC time, about any team, in feed order. Writes a receipt of the whole feed it read to `changes/<feed>-<time digits>.json` | `src/plugin/changes.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `brief-changes` | Keeps the followed teams' events, collapses superseded ones, and submits finals, schedule changes and availability | `agent`, with `list_events`; reference `pin_changes` |
| `list-events` | Lists a feed's events after a time, so a person can read the raw log | `tool` (`list_events`) |

## The task

Before the agent starts, NanoAgent runs `pin_changes` with the task input in a
scratch workspace the agent never sees, and pins its output. The agent then has
`list_events` and `submit`, and two steps: `list_events` once with the task's
feed and time, then `submit`.

The tool filters by time; the agent filters by team and collapses. An event is
news when it was published strictly after the visit and concerns a followed
team (home or away for game events, the player's team for availability). For
each game, only the latest final counts, and a schedule change is listed only
while no later final settles the game. For each player, only the latest status
counts. Finals and schedule changes are ordered by time (earliest first) then
game id, availability by the player field's full text in plain string order
(first name first), and `unchanged` is true exactly when all three lists are
empty.

## Ground truth

The ground truth is the pinned feed, never a stored answer. The rules in
`src/plugin/rules.py` (`verifier/rules.py` is a byte-for-byte copy, enforced
by a test) define everything the verifier re-derives:

- A **time** is `YYYY-MM-DDTHH:MM:SSZ` (calendar and clock checked), so times
  compare as text; **strictly after** means `at > since`.
- An **event** is one flat record whose kind (`final`, `postponed`,
  `rescheduled`, `availability`) decides which fields are set; the data rules
  refuse any other shape, a final without a winner, or a feed out of order.
- **Latest** is the greatest `seq`, the feed's own order.
- Each bundled feed's canonical-JSON sha256 is recorded in the rules, so a
  pinned or received feed that is not the bundled one is refused.
- **This run's receipt.** The answer key records when it was pinned and
  `list_events` records when it wrote its receipt, both UTC times; a receipt
  written before the answer key was pinned is an earlier run's and fails
  `agent-read`.

The two feeds (`src/plugin/data.py`) are fictional. `feed-a` holds a final
corrected 20 minutes later (g28), a game postponed, rescheduled and then
played (g27), a game postponed and then played (g33), a game postponed with no
later final (g35), players whose status moves through questionable, out and
available, an event at exactly `2026-11-03T00:00:00Z` (a boundary visit time),
and events about teams nobody follows. `feed-b` is a shorter log with the same
patterns.

## Constraints

`verifier/task.py` judges the submission against 11 constraints, in order.
Every entry of the verdict's `details.constraints` has the keys
`{id, constraint, ok, expected, actual, message}`; `ok` is `true`, `false`, or
`null` when a check it needs did not hold.

| # | id | What it checks |
|---|---|---|
| 1 | `answer-key` | The answer key is pinned for this task's feed, teams and time |
| 2 | `answer-key-data` | The pinned events are the bundled feed (sha256) and the pinned brief follows the rules on them |
| 3 | `task-echo` | The submission names the task's feed, teams and time |
| 4 | `agent-read` | `list_events` was called in this run for this feed and time: its receipt holds the pinned feed and was written after the answer key was pinned |
| 5 | `well-formed` | No game is listed twice among the finals or among the schedule changes, and no player twice (an unknown game or player is judged as a wrong entry by 7, 9 or 10) |
| 6 | `finals-complete` | Every followed game with a final after the visit is listed |
| 7 | `no-extra-finals` | No other game is listed as a final (the message says why it is not news) |
| 8 | `finals-exact` | Each final carries the latest score, its teams and its time, in order |
| 9 | `schedule-exact` | The schedule changes are exactly the followed games whose latest event is a schedule change |
| 10 | `availability-exact` | The availability entries are exactly the followed players' latest status |
| 11 | `unchanged-flag` | `unchanged` is true exactly when the three lists are empty |

Valid only when all 11 hold, with score 1.0. Any failure among 1 to 4 scores
0; a malformed brief (5) scores 0; otherwise the score is one F1 over the
entries of all three lists pooled, each tagged with its list (an entry counts
only when every field is right), at most 0.99, so an empty brief for a week
with any news scores 0 and an unknown game or player counts as one wrong
entry. The verdict's details also give each list's own F1. Every tool call is checked as
well: `verify_input` refuses a time that is not a UTC time, an empty or
repeated team list, and `verify_output` holds `list_events` to its own receipt
and the answer key to the rules applied to the pinned feed.

## Limitations

- **Fixed feeds.** Only the two bundled feeds can be judged; a live feed would
  need a reference tool that pins what it fetched, as the answer key does here.
- **The receipt is tied to the run by the clock, not by a run id.** A receipt
  written before the answer key was pinned is refused, so a receipt an earlier
  task left in the workspace no longer passes; two runs of the same input in
  the same second could still share one. A host-given run id would close that.
- **The plan is guidance.** The verdict judges the submission and the receipt,
  not how many tool calls were made.
- **Supersession is by feed order only.** A correction is whichever event
  came later in the feed; the rules do not read the events' text.
- **Small feeds.** 14 to 28 events, so every event after the visit fits one
  tool answer and the agent's reasoning.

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
├── src/plugin/      # the MCP server (__main__.py), the tools (changes.py), the rules (rules.py) and the feeds (data.py)
├── tests/           # the rules, the tools, the data's hashes, and the verifier on gold, broken, malformed and boundary runs
├── ui/              # how the page draws the outputs: renderers.js and renderers.css (the schema drawing)
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: one module per tool, the task's 11 constraints in task.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`.
`list_events` writes its receipt there, under `changes/`, so a run that went
wrong can be read back. Run the tool task from NanoAgent with a config naming
`task: list-events` and a JSON file such as
`{"feed": "feed-a", "since": "2026-11-03T00:00:00Z"}` as its `arguments`; run
the agent task with `nanoagent plugin agent` and a JSON file such as
`{"feed": "feed-a", "teams": ["Harbor Lynx", "Delta Otters"], "since": "2026-11-03T00:00:00Z"}`.
