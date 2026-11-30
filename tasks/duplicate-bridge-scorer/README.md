# Duplicate Bridge Scorer

A `nanoagent.plugin/v0001` plugin with the structure of NanoAgent's reference plugin,
[arxiv-source](https://github.com/zeyuyang8/arxiv-source). Its task, `score-board`, gives an agent
one board of a duplicate contract-bridge pairs session. The agent reads every table's contract,
declarer and tricks, works out each table's North-South score under the scoring table of Law 77
of the Laws of Duplicate Bridge (2017), then matchpoints the board, saves the result and submits
it. The answer is unique, and a rule-based verifier checks it with nine named checks: it scores
and matchpoints the board again with its own code, independent of the answer key. Everything runs
offline on bundled data. The two club sessions, their pair numbers and every result are fictional.

## Tools

| Tool | Does | Code |
|---|---|---|
| `list_sessions` | Lists the bundled sessions, each board's number and how many tables played it | `src/plugin/boards.py` |
| `get_board` | One board's `dealer` (N/E/S/W), `vul` (`None`, `NS`, `EW` or `Both`) and every table's result in table order, with short keys: `t` table, `ns`/`ew` pair numbers, `c` contract, `by` declarer, `tk` tricks won by declarer | `src/plugin/boards.py` |
| `save_scores` | Writes the scores it is given to `scores/<session>-board<N>.json` (replacing an earlier save) and returns them with that `path`. It checks only their shape (one row per table that played the board, in table order; `top` not negative; each `ns_score` a multiple of 10 from -7600 to 7600; each `ns_mp`/`ew_mp` a multiple of 0.5 from 0 to the given `top`) and computes nothing | `src/plugin/save.py` |
| `pin_board_scores` | The answer key, never an agent's tool: every table's Law 77 North-South score and matchpoints, computed plainly, with the board's dealer, vulnerability and results and the sha256 of the data | `src/plugin/scoring.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `score-board` | Scores one board under Law 77 and matchpoints it | `agent`, with `list_sessions`, `get_board` and `save_scores`; reference `pin_board_scores` |
| `get-board` | Shows one board's dealer, vulnerability and every table's contract, declarer and tricks | `tool` (`get_board`), judged as that tool's output |

## The task

Input (`BoardInput`): `session` (`riverside-2026-10-06` or `riverside-2026-10-13`) and `board` (a
board of that session: 1 to 12 in the first, 17 to 28 in the second). Before the agent starts,
NanoAgent runs `pin_board_scores` on the input in a scratch workspace; its `verify_input` refuses an
unknown session and a board the session does not hold, so a malformed task never reaches an agent.

The plan the instructions prescribe fits RUSH Lab's limits for agent runs (6 model turns, 2,048
tokens per reply, reasoning included): turn 1 `get_board`; turn 2 score every table (one short line
of arithmetic each) and `save_scores`; turn 3 `submit` exactly what `save_scores` returned; one turn
spare to fix a refused save. `list_sessions` is offered but not needed. `get_board` returns at most
about 770 characters (8 tables) and the submission at most about 600.

Output (`ScoresOutput`, what `save_scores` returns): the input echoed; `top`; `rows`, one per table
that played the board in increasing table order, each `{table, ns_score, ns_mp, ew_mp}`; and
`path`, the saved file. Success means all nine verifier checks hold: the file was saved by
`save_scores` and equals the submission, and every table's score and matchpoints and the top are
the answer key's.

## Rules

Every rule the answer follows, as the task's instructions state it.

**The contract.** `PASS` (passed out), or a level 1-7, a strain `C`, `D`, `H`, `S` or `NT`, then `X`
when doubled or `XX` when redoubled: `3NT`, `4SX`, `6HXX`. Declarer `N` or `S` plays for North-South,
`E` or `W` for East-West. The declaring side is vulnerable when the board's `vul` is `Both` or names
that side (`NS` or `EW`): on an `EW` board, a contract by North is not vulnerable. The contract needs
level + 6 tricks.

**Contract made** (tricks won ≥ level + 6). The declaring side scores the sum of:

- *Trick score*, for the tricks bid only: clubs and diamonds 20 each, hearts and spades 30 each,
  notrump 40 for the first and 30 for each after; doubled ×2, redoubled ×4.
- *Overtricks*, each: undoubled at trick value (20 in clubs and diamonds, 30 in hearts, spades and
  notrump); doubled 100 not vulnerable, 200 vulnerable; redoubled 200 / 400.
- *Game bonus* 300 not vulnerable, 500 vulnerable, when the trick score (after doubling) is 100 or
  more; otherwise the *part-score bonus* 50. Overtricks never count toward game.
- *Slam bonus*: small slam (level 6) 500 / 750, grand slam (level 7) 1000 / 1500.
- *For making a doubled contract* 50, a redoubled one 100.

**Contract defeated** (undertricks = level + 6 − tricks won). The defenders score:

- undoubled: 50 per undertrick not vulnerable, 100 vulnerable;
- doubled, not vulnerable: 100 for the first, 200 each for the second and third, 300 each after:
  1 to 5 down is 100, 300, 500, 800, 1100;
- doubled, vulnerable: 200 for the first, 300 each after: 1 to 4 down is 200, 500, 800, 1100;
- redoubled: twice the doubled amount (not vulnerable 200, 600, 1000, 1600; vulnerable 400, 1000, 1600).

**North-South's score** (`ns_score`) is the points when North-South score them and minus the points
when East-West do. A passed-out board scores 0.

**Matchpoints** (ACBL style). With n tables on the board, `top` = n − 1. A table's `ns_mp` is 1 for
each other table with a lower `ns_score` plus 0.5 for each other table with an equal one; `ew_mp` =
`top` − `ns_mp`. So every table level with all the others gets `top`/2, and the `ns_mp` of a board
add up to n × `top` / 2.

**Rows** are one per table that played the board, in increasing table order, with the table numbers
`get_board` gives (a missing number is a table that did not play the board).

Worked examples (all appear in the data):

| Result | Vulnerable | Made up of | `ns_score` |
|---|---|---|---|
| `3NT` by S, 9 tricks | no / yes | 100 + 300 / 100 + 500 | 400 / 600 |
| `4S` by N, 10 tricks | no / yes | 120 + 300 / 120 + 500 | 420 / 620 |
| `2S` by N, 10 tricks | yes | 60 + 60 overtricks + 50 part-score (not game) | 170 |
| `4C` by N, 11 tricks | no | 80 + 20 + 50 (four of a minor is a part-score) | 150 |
| `2HX` by S, 8 tricks | no | 120 (doubled into game) + 300 + 50 | 470 |
| `1NTX` by N, 9 tricks | no | 80 + 50 part-score + 2 × 100 + 50 | 380 |
| `2SXX` by N, 9 tricks | yes | 240 + 400 + 500 + 100 | 1240 |
| `6S` by S, 13 tricks | yes | 180 + 30 + 500 + 750 | 1460 |
| `7NT` by S, 13 tricks | yes | 220 + 500 + 1500 | 2220 |
| `4H` by E, 10 tricks | E-W yes | 120 + 500 to E-W | −620 |
| `5DX` by W, 8 tricks | no | 3 down doubled: 100 + 200 + 200 to N-S | +500 |
| `4HX` by W, 6 tricks | E-W yes | 4 down doubled: 200 + 300 + 300 + 300 to N-S | +1100 |
| `4S` by N, 8 tricks | no | 2 down: 50 + 50 to E-W | −100 |
| `PASS` | | | 0 |

Board 2 of `riverside-2026-10-06` (8 tables, top 7): the scores 600, 620, 620, 630, −100, 600, 650,
170 at tables 1-8 give `ns_mp` 2.5, 4.5, 4.5, 6, 0, 2.5, 7, 1 (table 1's 600 beats −100 and 170 and
ties table 6: 2 + 0.5), and `ew_mp` 7 minus each.

## Data

`src/plugin/data/sessions.json`, sha256
`5a15de80e52a693ba8432a10b8026a769f86fee799573897a529c10b39ca65fd` (`tests/test_tools.py` holds the
same value, so a changed file fails the tests; every answer key records the sha256 it read, and the
verifier compares it with the file's). Both sessions are fictional ("Riverside Bridge Club", Tuesday
pairs on 6 and 13 October 2026) and the file was written by hand for this plugin: there is no
generator. North-South pairs are numbered by their table, East-West pairs after them. Each board has
its `board` number, `dealer`, `vulnerability` and `results`, each result its `table`, `ns_pair`,
`ew_pair`, `contract`, `declarer` (empty when passed out) and `tricks` (won by declarer, 0 when
passed out). A board lists only the tables that played it, so table numbers can have gaps.

Dealer and vulnerability follow the standard 16-board rotation: board b's dealer is N, E, S, W for
(b − 1) mod 4 = 0, 1, 2, 3, and its vulnerability for (b − 1) mod 16 + 1 = 1 to 16 is None, NS, EW,
Both, NS, EW, Both, None, EW, Both, None, NS, Both, None, NS, EW. `src/plugin/data.py` refuses the
file on load unless every board follows it and every result is well formed (a valid contract, a
declarer and 0-13 tricks, or `PASS` with neither; tables increasing; no pair twice on a board).
`tests/test_scoring.py` checks every board against the rotation written out by hand.

Every board was scored and matchpointed by hand (the golden boards in `tests/test_scoring.py`), and
the boards are built so that every rule decides something:

| Session, board | Dealer, vul | Tables | What it exercises |
|---|---|---|---|
| `…-10-06` 1 | N, None | 8 | The doubled ladder not vulnerable: `5DX` by E/W 1 to 5 down, +100, +300, +500, +800, +1100; `3NT=` 400 v `4S=` 420 |
| `…-10-06` 2 | E, NS | 8 | `3NT=` 600 v `4S=` 620 vulnerable; `2S+2` 170, not game; two ties |
| `…-10-06` 3 | S, EW | 8 | The doubled ladder vulnerable: `4HX` by E/W 1 to 4 down, +200, +500, +800, +1100; `4HX=` −790; `3H+1` −170 |
| `…-10-06` 4 | W, Both | 8 | `7NT=` 2220, `7S=` 2210, slams with an overtrick (`6NT+1` 1470 twice, `6S+1` 1460), `7NT-1` −100 |
| `…-10-06` 5 | N, NS | 8 | `2SX+1` 870 and `2SXX+1` 1240 vulnerable, `2SXX-1` −400; three tables tied on 140 |
| `…-10-06` 6 | E, EW | 8 | Every table `4H=` by E or W: −620 everywhere, 3.5 matchpoints each |
| `…-10-06` 7 | S, Both | 7, no table 4 | Two tables passed out (0, tied), `2HX-2` by W +500 |
| `…-10-06` 8 | W, None | 7, no table 8 | `2HX=` 470, `1NTX+2` 380, `2HX-1` −100 |
| `…-10-06` 9 | N, EW | 7, no table 7 | E-W declarers: `3NT=` −600 v `4S=` −620 (two ties), `4SX=` −790, `3NT-1` +100 |
| `…-10-06` 10 | E, Both | 6 | `4HXX=` 1080, `4HXX-2` −1000, `5CX-2` by E +500 |
| `…-10-06` 11 | S, None | 6 | `5C=` 400 ties `3NT=` 400; `3C+2` and `4C+1` both 150; three pairs of ties |
| `…-10-06` 12 | W, NS | 6 | Passed out at every table: 0, 2.5 matchpoints each |
| `…-10-13` 17 | N, None | 6 | `1HXX+2` by W −920, `1HX+1` −260, `1H+2` ties `2H+1` at −140 |
| `…-10-13` 18 | E, NS | 4 | `5DX` by E/W 2 and 3 down not vulnerable (+300, +500) against `3NT=` 600 and `4S=` 620 |
| `…-10-13` 19 | S, EW | 6 | E-W slams vulnerable: `6S=` −1430, `6NT=` −1440, `6SX=` −1660; `7SX-1` +200 |
| `…-10-13` 20 | W, Both | 5, no table 5 | `3NT=` 600 twice v `4S=` 620, `3NT+2` 660 |
| `…-10-13` 21 | N, NS | 5 | N-S doubled vulnerable: `4SX-1` −200 ties undoubled `4S-2`; `4SX-3` −800 |
| `…-10-13` 22 | E, EW | 4 | E-W minors vulnerable: `2D=` −90, `2DX=` −180 (still a part-score), `3DX=` −670 |
| `…-10-13` 23 | S, Both | 6 | `7SX=` 2470, `7S=` 2210, `7HX-4` by E +1100 |
| `…-10-13` 24 | W, None | 4 | Every table `4S=` 420: 1.5 matchpoints each |
| `…-10-13` 25 | N, EW | 5 | `2HXX-1` by E +400, `2HX=` by E −670 |
| `…-10-13` 26 | E, Both | 6 | `3NTX+1` 950, `3NTX-1` −200, `4SX-5` by E +1400 |
| `…-10-13` 27 | S, None | 6 | `1NTXX` by E/W: 2 down +600, 3 down +1000, made −560 |
| `…-10-13` 28 | W, NS | 5, no table 3 | `5D=` ties `3NT=` at 600; one table passed out |

Boards 17 to 28 have the dealers and vulnerabilities of boards 1 to 12, so the rotation's wrap past
16 is tested.

## Verifier

`verifier/score.py` judges a `score-board` submission with nine checks, in this order. Each is
`{id, ok, expected, actual, message}` in `details.checks`; `ok` is `true`, `false`, or `null` when a
check it needs failed (the two checks that need the answer key are not run without one). The
verdict is valid only when all nine hold. `message` is the first failing check's id and message plus
how many more fail, or on success every table's score and N-S matchpoints. `details` also holds
`rows_correct`, the answer key's `expected_rows`, and `score_lines`, how each table's correct score is
made up.

**Score.** 0 when `reference`, `echo`, `saved-file` or `file-matches` fails (no trusted answer key,
or no saved submission that is this board's). Otherwise the share of the board's answer items that
are right: each of the n rows (table, `ns_score`, `ns_mp` and `ew_mp` all equal to the answer key's
row at the same position) and the `top`, out of n + 1, or out of rows + 1 when more rows than tables
are submitted. A valid verdict scores 1.0 and an invalid one less. Example: on a 4-table board with
one wrong score that does not change the matchpoints, 4 of 5 items are right: 0.8.

| # | id | What it checks | Example failure message |
|---|---|---|---|
| 1 | `reference` | The answer key is present, for this board, pinned from the bundled file (its sha256); the bundled board's and the answer key's dealer and vulnerability are the rotation's (the verifier's own table); its results are the bundled board's; its top is tables − 1; each of its rows equals the verifier's own scoring and matchpointing (`verifier/scoring.py`) | `No reference: pin_board_scores did not run for this task` |
| 2 | `echo` | `session` and `board` are the task's | `The submission is for another board: it names board 3 (expected 2)` |
| 3 | `saved-file` | `path` is `scores/<session>-board<N>.json`, the file is inside the workspace (no `..`, absolute path or symlink out), at most 1 MB, UTF-8 JSON, an object | `No file at scores/riverside-2026-10-06-board2.json: call save_scores and submit what it returns` |
| 4 | `file-matches` | The file holds exactly the submission but its `path` (compared as canonical JSON, so `2` is not `2.5` and `7.0` is not `7`) | `The saved file differs from the submission in rows: submit exactly what save_scores returned` |
| 5 | `tables` | One row per table that played the board, each once, in table order (from the bundled data, not the answer key) | `The rows must give each of the 8 tables that played the board once, in table order: table 8 is missing` |
| 6 | `top` | `top` = tables − 1 (from the bundled data) | `top is 7, expected 6: 7 tables played the board, and the top is tables - 1` |
| 7 | `ns-scores` | Each table's `ns_score` is the answer key's; the message says how the right score is made up | `A table's ns_score is not its Law 77 score: table 6: ns_score -740 (expected -790: 4HX= by E, vul: 240 tricks + 500 game + 50 for making it doubled = 790 to E-W)` |
| 8 | `matchpoints` | Each table's `ns_mp` and `ew_mp` are the answer key's | `A table's matchpoints are not the answer key's: table 2 (ns_score 500): ns_mp 1.5 (expected 1), ew_mp 1.5 (expected 2); table 3 (ns_score 600): ns_mp 1.5 (expected 2), ew_mp 1.5 (expected 1)` |
| 9 | `mp-sums` | Without the answer key: `ns_mp` + `ew_mp` = top on every row and the `ns_mp` add up to n × top / 2 | `The matchpoints do not add up: the ns_mp add up to 12, not 6 x 5 / 2 = 15` |

Scores and matchpoints are integers and multiples of 0.5, so they are compared exactly; there is no
tolerance. The verifier never imports `src/`: it reads `sessions.json` itself (`verifier/data.py`),
writes the rotation out as its own table, and scores with a different method from the answer key's
(trick by trick and undertrick by undertrick, matchpoints by comparing every pair of tables, where
the answer key uses closed forms and a sorted list). A bug in either scorer shows up as a `reference`
failure, and `tests/test_scoring.py` runs both on every contract, trick count and vulnerability.
`verify_task` never raises on a value that fits the contract: a missing, oversized, non-JSON,
non-UTF-8 or deeply nested file, a path that escapes the workspace, duplicate, missing, extra or
reordered rows, NaN or infinite matchpoints, huge integers, empty rows and a missing reference all
give `valid: false` with a message.

Every tool call is checked too. `verify_input` refuses an unknown session or board (`get_board`,
`save_scores`, `pin_board_scores`) and misshapen scores (`save_scores`, the same shape rules the tool
applies). `verify_output` holds `list_sessions` and `get_board` to the bundled file and the rotation,
`save_scores` to its input and to the file it wrote, and `pin_board_scores` to check 1. The
`get-board` task is judged as its tool's output is.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no network), tools, tasks and the task's instructions
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable names this plugin needs (none)
├── src/plugin/      # the MCP server (__main__.py), the data loader (data.py), the lookups (boards.py),
│                    #   save_scores (save.py), the answer key (scoring.py) and data/sessions.json
├── tests/           # test_scoring.py (hand-worked golden scores and boards), test_tools.py, test_verifier.py
├── ui/              # renderers.js draws a ScoresOutput as a table of the board's rows
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: one module per tool, score.py for the task, its own
                     #   data reader (data.py) and scorer (scoring.py)
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest           # 347 tests, offline
uv run ruff check .
```

Tests are named by category: `test_correct_*` (239: every board's answer key saved and approved;
the answer key and the verifier's scorer against 74 hand-worked Law 77 scores; every board against
its hand-scored golden rows and the rotation; the tools' outputs approved), `test_incorrect_*` (15:
a wrong sign for an E-W declarer, 3 down doubled not vulnerable as 600, the bonus for making a
doubled contract forgotten, a game bonus on a part-score, N-S and E-W matchpoints swapped, the top
taken as the number of tables, ties given no half point, a file that disagrees with the submission
or was tampered with, a submission for another board, missing, extra, repeated or reordered tables),
`test_missing_*` (3: no saved file, no reference, no rows), `test_malformed_*` (75: task inputs,
contracts and data files refused; save inputs refused; files that are not JSON, not UTF-8, too large,
too deep, a folder, a symlink out, unsafe paths; tampered answer keys; submissions that break the
contract; NaN, infinite and huge values; tool outputs that differ from the data) and
`test_boundary_*` (15: passed-out and all-equal boards, a passed-out table among played ones, 4 and
8 tables, table numbers with a gap, E-W declarers made and defeated, the doubled and redoubled
scores the task names, one wrong row's partial score, boards past 16, the matchpoint totals, the two
scorers agreeing on every contract and trick count, compact tool outputs).

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`; `save_scores` writes
only `scores/` inside it. Run the tool task through NanoAgent (from its checkout):

```bash
# run.yaml:
# _ > nanoagent.cli.plugin.PluginRunConfig:
# plugin: <this folder>
# task: get-board
# arguments: <args.json holding {"session": "riverside-2026-10-06", "board": 7}>
# inputs: []
# timeout: 120.0
uv run nanoagent plugin run config=run.yaml home=<run folder>
```

The agent task runs with `nanoagent plugin agent` and a model. Without one, scripted cases replay
the agent's tool calls through the real MCP server, pin the answer key as NanoAgent does, and hand
the submission to the sandboxed verifier; each case states the outcome it expects. Sixteen cases
(correct, incorrect, missing, malformed, boundary) live outside the plugin, in the course
repository's `evidence/cases/duplicate-bridge-scorer/`:

```bash
<nanoagent>/.venv/bin/python evidence/replay.py plugins/duplicate-bridge-scorer evidence/cases/duplicate-bridge-scorer
```

## Limitations

- **Scoring only, no play.** The data gives each table's final contract, declarer and tricks; the
  task never checks that a result is possible with some deal (there are no hands), so a board's
  results need not come from one deal.
- **One scoring method.** Matchpoints only, ACBL style (1 per table beaten, 0.5 per tie, top = tables
  − 1). No IMPs, no Neuberg or other factoring for boards played fewer times, no adjusted or
  artificial scores (Law 12), no average-plus or fouled boards, no honour bonuses (they are not
  scored in duplicate) and no rounding: every matchpoint is a multiple of 0.5.
- **Both scorers are this plugin's.** The answer key and the verifier's scorer are written
  independently but by the same author from the same reading of Law 77; a shared misreading would
  pass both. The 74 hand-worked scores and 24 hand-scored boards in `tests/test_scoring.py`, taken
  from the Law 77 table and not from either scorer, are the guard against that.
- **Small, fictional data.** Two invented sessions, 24 boards, 149 table results. The agent can
  only be tested on these 24 boards.
- **One file per board.** Saving twice replaces the file; two runs of the same task in one
  workspace share it, and the verifier cannot tell which run wrote it.
