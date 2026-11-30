# Grid Game Replay Validator

An original COMP 480/580 plugin by Charlie Esparza. Replay a short action log on a small deterministic dungeon, then save the final position, inventory, grid and invalid-action indices. The agent computes the state; a separate read-only verifier checks it against the original level. All three maps are original synthetic data bundled in the package. No external dataset, network service, credentials or interactive game engine is needed.

## Tools

- `pin_level`: privately pins the original task, original grid and pre-existing run tokens before the agent starts. It is the task's reference, not exposed to the agent.
- `read_level`: returns `run`, `task` and the original `grid`, and saves a receipt. It does not replay moves, mark valid actions, update inventory or supply an answer.
- `save_replay`: saves the proposed state unchanged to `replays/<run>.json`. It does not simulate or repair the answer.
- Task `replay-grid`: agent runner using `read_level`, `save_replay`, then framework `submit`.

The agent handles sequential state transitions: movement, blocking, one-time pickups, consuming keys, permanent door openings, terminal escape, and invalid-action reporting. The scripted smoke and tests are local checks, not actual model attempts.

## Exact rules

Input has `case_id` (`tutorial`, `doors` or `boundary`) and `actions`, a list of 0 through 24 strings from `U`, `D`, `L`, `R`, `W`. Unknown actions are malformed input, not replay events.

Coordinates are zero-based `(x, y)`, with x increasing right and y increasing down. Rows run top to bottom. Find the single `S` for the initial position. Initially keys and coins are zero and escaped is false. `S` becomes ordinary floor `.` in the final grid; do not draw the player into the grid.

| Tile | Meaning |
| --- | --- |
| `#` | Wall: attempting to enter is invalid |
| `.` | Floor |
| `S` | Initial position; treat as floor |
| `K` | Pick up one key automatically, then replace with `.` |
| `D` | Locked door: entering requires and consumes one key, then replaces it with `.` permanently |
| `C` | Pick up one coin automatically, then replace with `.` |
| `E` | Exit: entering sets escaped true; the tile stays `E` |

Actions `U`, `D`, `L`, `R` attempt a one-cell move up, down, left or right. A `D` action means down; a `D` tile means door. Moving beyond the rectangle, into a wall or into a closed door with no key is invalid. Invalid actions change nothing; record their zero-based indices and continue. A failed door attempt never consumes a key.

`W` waits in place and is valid before escape. Once the player enters `E`, **every later action, including waiting, is invalid**. The entry action itself is valid. There is no inventory requirement for the exit. Revisiting consumed pickups gives nothing; revisiting an opened door costs nothing. No actions means the initial state with only `S` changed to `.`.

The output has `run`, `task`, `x`, `y`, `keys`, `coins`, `escaped`, `grid`, `invalid_actions`. Copy run and task exactly from the read result. Preserve grid dimensions, walls, exit and untouched tiles. List precisely the invalid action indices, ascending and without duplicates. A correct replay can legitimately include invalid actions or end without escaping; neither implies a failed verifier verdict.

## Original maps

### tutorial: pickup, door, coin, exit

```text
#######
#SKDCE#
#..#..#
#C....#
#######
```

### doors: multiple keys and adjacent doors

```text
########
#S.DD.E#
#K.#K.C#
#..C...#
########
```

### boundary: no enclosing wall; bounds must be checked

```text
S.K
.D.
C#E
```

## Artifacts and independent verification

The framework supplies `NANOAGENT_WORKSPACE`. Paths below are relative to that directory:

- `replays/<run>.read.json`: original task and grid receipt.
- `replays/<run>.json`: actual saved proposal, exactly equal to the final submission.

The verifier uses only pure standard-library code and reads the workspace without changing it. Its oracle keeps an immutable coordinate-to-tile map plus sets of collected keys, collected coins and opened doors. Inventory is derived from set sizes. The scripted test solver instead mutates a character grid and inventory counters. Neither imports the other's logic or calls a model. Handwritten expected states test the rules independently of both implementations.

The final task verifier checks the pinned originals, run freshness, receipt, saved report and every final-state field. It reports field-specific expected and actual values on a mismatch. Wrong proposals are saved unchanged and rejected by the task verifier. Tool hooks check input validity and faithful persistence; a save hook passing does not establish that the replay is correct.

## Layout

`contract.py` declares typed inputs/outputs and Enum choices. `nanoagent.yaml` declares the tools, task instructions and permissions. `src/plugin/` holds the MCP server and one module per tool; `src/plugin/data/` holds the bundled levels. `verifier/` contains separate read-only checks. `tests/` contains unit and real MCP stdio tests. `ui/` uses the default schema renderer, and `product/` holds product metadata. `pyproject.toml` and `uv.lock` describe the reproducible installation.

## Develop and run

Requires Python 3.12+, Git and uv. Run from the folder containing this README, `pyproject.toml`, `contract.py` and `nanoagent.yaml`:

```bash
uv sync --frozen --extra dev
uv run --frozen python -m plugin.smoke
uv run --frozen pytest -q
uv run --frozen ruff check .
uv lock --check
```

The smoke uses a handwritten answer to four right moves on `tutorial`, then checks the real saved report. Tests cover handwritten states, locked doors, two consumed keys, revisits, walls, open boundaries, post-exit actions, empty action lists, the 24-action boundary, malformed values, incorrect states, missing/tampered files, prior runs and real MCP stdio. Fixed-seed random action sequences compare two separately implemented state machines. No test calls OpenRouter or an LLM. Dependency installation may use the network; the installed plugin needs none.

For WSL development with source in Windows Documents, use a Linux-side environment if installation on `/mnt/c` has caused errors:

```bash
mkdir -p "$HOME/.venvs"
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/ce52-grid"
export UV_CONCURRENT_INSTALLS=1
uv sync --frozen --extra dev
```

Repeat the exports in each new WSL terminal used for this project. Do not commit the environment. Runtime is `uv run --frozen python -m plugin`; the framework supplies the workspace. Directly starting the server waits for MCP messages; use the smoke for a quick local check.

## RUSH Lab validation inputs

Once the platform can open the installed plugin, ask it to run `replay-grid` with these inputs. Save the actual model output and verifier verdict, including failures. The expected answers below are local reference checks, not claims of hosted success.

### 1. Small successful escape

```json
{"case_id":"tutorial","actions":["R","R","R","R"]}
```

Expected position `(5,1)`, keys `0`, coins `1`, escaped `true`, invalid actions `[]`. Final grid:

```json
["#######","#....E#","#..#..#","#C....#","#######"]
```

### 2. Locked door without a key

```json
{"case_id":"doors","actions":["R","R"]}
```

Expected position `(2,1)`, keys `0`, coins `0`, escaped `false`, invalid actions `[1]`. The final grid is the original doors map with `S` replaced by `.`. Both doors and both keys remain untouched.

### 3. Bounds, a locked door, a wall and a post-exit wait

```json
{"case_id":"boundary","actions":["U","L","W","R","D","R","U","L","D","D","R","D","W"]}
```

Expected position `(2,2)`, keys `0`, coins `0`, escaped `true`, invalid actions `[0,1,4,6,9,12]`, grid `["...","...","C#E"]`.

### 4. Two keys, two doors and a door revisit

```json
{"case_id":"doors","actions":["D","D","R","R","R","U","U","L","R","R","R"]}
```

Expected position `(6,1)`, keys `0`, coins `1`, escaped `true`, invalid actions `[]`, grid `["########","#.....E#","#..#..C#","#......#","########"]`.

### 5. Empty and maximum-length boundaries

```json
{"case_id":"tutorial","actions":[]}
```

Expected position `(1,1)`, zero inventory, escaped false, invalid actions `[]`, grid with only `S` replaced by `.`.

```json
{"case_id":"tutorial","actions":["R","R","R","R","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W","W"]}
```

Expected state equals example 1, except invalid actions are every index from `4` through `23` inclusive. The final 20 waits are invalid because the player already escaped.

## Publish and evidence

Create a separate public GitHub repository named `ce52-grid-game-replay-validator`. Include source, tests, verifiers, contracts, maps, UI metadata, `uv.lock`, `.gitignore` and the comment-only `.env`. Exclude `.venv`, caches, generated replay artifacts and credentials. The plugin requires no secret; keep the course model key in RUSH Lab settings.

Submit the repository URL through the marketplace after reviewing its publication terms. Packaging checks do not establish replay correctness or model success. If plugin pages still fail with a 502, retain the platform error and relevant redacted logs, and distinguish local validation from hosted model runs in the report. Actual desktop integration and model behavior must be tested once the loading issue is resolved.

Keep task inputs, actual model outputs, test logs, verifier verdicts and platform failure evidence outside the plugin repository and include them in the course PDF report.

## Limitations

This is a replay task, not an interactive game or path planner. The three tiny levels and 24-action cap deliberately bound the state and output. There is no combat, health, randomness, diagonal movement, hidden information, timer or network data. The task judges exact replay, not whether a sequence is a good strategy or reaches the exit.

The agent may confuse directions, door tiles, repeated pickups or terminal-state rules. A model failure can still be valid experimental evidence; report it honestly. The oracle and baseline share the specification despite using separate algorithms, so conceptual mistakes remain possible. Pinned inputs and prior-run checks prevent ordinary stale-result reuse, not arbitrary host compromise. Passing local tests and packaging checks does not establish hosted success or guarantee a grade.
