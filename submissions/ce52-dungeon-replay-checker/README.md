# Dungeon Replay Checker

An original COMP 480/580 plugin by Charlie Esparza. The agent replays a short action log on a small deterministic dungeon, then saves the final position, inventory, grid and invalid-action indices. A separate read-only verifier checks the result against the original level. All three maps are original synthetic data bundled in the package; no external dataset, network service, credentials or game engine is needed.

## Tools

- `pin_level`: reference tool. Pins the original task, original grid and any pre-existing run tokens before the agent starts. It is not available to the agent.
- `read_level`: returns `run`, `task` and the original `grid`, and saves a receipt. It does not replay moves, mark valid actions, update inventory or supply an answer.
- `save_replay`: saves the proposed state unchanged to `replays/<run>.json`. It does not simulate or repair the answer.
- Task `replay-grid`: agent runner using `read_level`, `save_replay`, then the framework's `submit`.

The agent handles the sequential state: movement, blocking, one-time pickups, consuming keys, permanent door openings, escape, and invalid-action reporting.

## Rules

Input: `case_id` (`tutorial`, `doors` or `boundary`) and `actions`, a list of 0 to 24 strings from `U`, `D`, `L`, `R`, `W`. Unknown actions are malformed input, not replay events.

Coordinates are zero-based `(x, y)`, with x increasing right and y increasing down; rows run top to bottom. The single `S` is the starting position. Keys and coins start at zero and escaped starts false. In the final grid `S` becomes floor `.`, and the player is not drawn.

| Tile | Meaning |
| --- | --- |
| `#` | Wall: entering is invalid |
| `.` | Floor |
| `S` | Start; treated as floor |
| `K` | Picked up automatically (one key), then replaced with `.` |
| `D` | Locked door: entering requires and consumes one key, then it becomes `.` permanently |
| `C` | Picked up automatically (one coin), then replaced with `.` |
| `E` | Exit: entering sets escaped true; the tile stays `E` |

- `U`, `D`, `L`, `R` try a one-cell move up, down, left or right. A `D` action means down; a `D` tile is a door.
- Moving outside the grid, into a wall, or into a closed door with no key is invalid. An invalid action changes nothing, its zero-based index is recorded, and the replay continues. A failed door attempt never consumes a key.
- `W` waits in place and is valid until the player escapes.
- Once the player enters `E`, **every later action, including waiting, is invalid**. The entry action itself is valid. The exit needs no inventory.
- Revisiting a consumed pickup gives nothing, and revisiting an opened door costs nothing.
- No actions means the initial state with only `S` changed to `.`.

The output fields are `run`, `task`, `x`, `y`, `keys`, `coins`, `escaped`, `grid`, `invalid_actions`. `run` and `task` are copied unchanged from the read result. The grid keeps its dimensions, walls, exit and untouched tiles. Invalid indices are ascending with no duplicates. A correct replay can include invalid actions or end without escaping, and neither is a failed verdict.

## Maps

**tutorial**: pickup, door, coin, exit

```text
#######
#SKDCE#
#..#..#
#C....#
#######
```

**doors**: multiple keys and adjacent doors

```text
########
#S.DD.E#
#K.#K.C#
#..C...#
########
```

**boundary**: no enclosing wall, so bounds must be checked

```text
S.K
.D.
C#E
```

## Examples

**1. Small successful escape**

```json
{"case_id":"tutorial","actions":["R","R","R","R"]}
```

Position `(5,1)`, keys `0`, coins `1`, escaped `true`, invalid `[]`, grid `["#######","#....E#","#..#..#","#C....#","#######"]`.

**2. Locked door without a key**

```json
{"case_id":"doors","actions":["R","R"]}
```

Position `(2,1)`, keys `0`, coins `0`, escaped `false`, invalid `[1]`. The grid is the original `doors` map with `S` replaced by `.`; both doors and both keys are untouched.

**3. Bounds, a locked door, a wall and a post-exit wait**

```json
{"case_id":"boundary","actions":["U","L","W","R","D","R","U","L","D","D","R","D","W"]}
```

Position `(2,2)`, keys `0`, coins `0`, escaped `true`, invalid `[0,1,4,6,9,12]`, grid `["...","...","C#E"]`.

**4. Two keys, two doors and a door revisit**

```json
{"case_id":"doors","actions":["D","D","R","R","R","U","U","L","R","R","R"]}
```

Position `(6,1)`, keys `0`, coins `1`, escaped `true`, invalid `[]`, grid `["########","#.....E#","#..#..C#","#......#","########"]`.

**5. Empty and maximum-length boundaries**

```json
{"case_id":"tutorial","actions":[]}
```

Position `(1,1)`, zero inventory, escaped false, invalid `[]`, grid with only `S` replaced by `.`.

```json
{"case_id":"tutorial","actions":["R","R","R","R","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W"]}
```

Same state as example 1, but every index from `4` through `23` is invalid, because the player had already escaped.

## Artifacts and verification

Paths are relative to the framework-provided `NANOAGENT_WORKSPACE`:

- `replays/<run>.read.json`: receipt of the original task and grid.
- `replays/<run>.json`: the saved proposal, equal to the final submission.

The verifier is pure standard-library code and never writes. Its oracle keeps an immutable coordinate-to-tile map plus sets of collected keys, collected coins and opened doors, and derives inventory from set sizes. The scripted test solver does it differently, mutating a character grid and inventory counters. Neither imports the other's logic, and handwritten expected states check the rules independently of both.

The task verifier checks the pinned originals, run freshness, the receipt, the saved report and every final-state field. A mismatch names the field with its expected and actual values. Tool-level checks only confirm valid input and faithful saving; they don't judge the replay.

## Layout

- `contract.py`, `nanoagent.yaml`: typed contracts, task instructions and permissions.
- `src/plugin/`: MCP server and one module per tool; `src/plugin/data/` holds the bundled levels.
- `verifier/`: separate read-only checks.
- `tests/`: handwritten states, locked doors, two consumed keys, revisits, walls, open boundaries, post-exit actions, empty and 24-action inputs, malformed values, wrong, missing and tampered outputs, prior runs, a real MCP stdio session, and fixed-seed random action sequences that compare two separately written state machines.
- `ui/`, `product/`: default schema renderer and product metadata.

## Run the checks locally

Requires Python 3.12+, Git and uv. From the folder containing `pyproject.toml` and `nanoagent.yaml`:

```bash
uv sync --frozen --extra dev
uv run --frozen python -m plugin.smoke
uv run --frozen pytest -q
uv run --frozen ruff check .
uv lock --check
```

The smoke runner replays four right moves on `tutorial` with a handwritten answer and checks the real saved report. No test calls a model. Dependency installation may use the network; the plugin itself needs none. The runtime command is `uv run --frozen python -m plugin`, and starting the server directly just waits for MCP messages.

## Limitations

This is a replay task, not an interactive game or path planner. The three small levels and 24-action cap keep the state and output bounded. There is no combat, health, randomness, diagonal movement, hidden information or timer. The task judges an exact replay, not whether a sequence is a good strategy or reaches the exit. A model may confuse directions, door tiles, repeated pickups or the post-exit rule. The oracle and test solver share the written spec, so a conceptual mistake could be shared despite separate algorithms. Prior-run checks guard against stale results, not a host with full file access.
