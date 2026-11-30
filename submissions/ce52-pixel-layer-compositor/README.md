# Pixel Layer Compositor

An original COMP 480/580 plugin by Charlie Esparza. The agent chooses each pixel's visible color after ordered, opaque rectangles are painted on a small canvas. Synthetic scenes and a deterministic, independent verifier make the task reproducible without external services or real image data.

## Tools

- `pin_canvas`: reference tool. Pins the original scene data, the task settings and any pre-existing run IDs. It is not available to the agent.
- `read_layers`: reads the canvas size and rectangles, clips the rectangle boundaries and returns them in the requested paint order. It does not compose the grid.
- `save_canvas`: writes the agent's grid exactly as proposed, without correcting colors or dimensions, to `canvases/<run>.json` inside `NANOAGENT_WORKSPACE`.
- Task `compose-canvas`: agent runner using `read_layers`, `save_canvas` and the framework's `submit`. Reference: `pin_canvas`.

## Task rules

- **Scenes:** `tutorial` (4x4), `clipping` (5x4), `stacked` (4x3) and `empty` (3x2). The input also picks `order` (`forward` or `reverse`) and a `background` from `.`, `R`, `G`, `B`, `Y`.
- **Coordinates:** `(0,0)` is the top left, x grows right and y grows down. Rectangles are half-open: `x0 <= x < x1` and `y0 <= y < y1`.
- **Painting:** layers are painted in the order returned, so later layers overwrite earlier ones. The tool has already reversed the list when `reverse` is requested, so the agent must not reverse it again. A rectangle that is empty after clipping paints nothing.
- **Colors:** every color is opaque, including `.`. There is no alpha blending or transparency, and uncovered pixels take the chosen background.
- **Output:** a list of rows from top to bottom, each a list of single color values from left to right. It must have exactly the scene's dimensions and include every pixel, not just the changed ones. `run` and `task` are copied unchanged from the read result, and the complete saved output is submitted unchanged.

## Examples

```json
{"case_id":"tutorial","order":"forward","background":"."}
```

Expected rows (shorthand): `BBB.`, `BRRR`, `BRRR`, `....`. The actual JSON is:

```json
[["B","B","B","."],["B","R","R","R"],["B","R","R","R"],[".",".",".","."]]
```

More inputs:

| Input | Expected rows (shorthand) |
| --- | --- |
| `{"case_id":"clipping","order":"forward","background":"."}` | `.BBBY`, `GBBBY`, `GG..Y`, `GG..Y` |
| `{"case_id":"stacked","order":"forward","background":"Y"}` | `RGGR`, `BB.B`, `RGGR` |
| `{"case_id":"empty","order":"reverse","background":"G"}` | `GGG`, `GGG` |

In `stacked`, a dot painted by the scene stays a dot even with a `Y` background.

## Verification

The verifier works from the original, unclipped rectangles and asks which layer covers each cell, which is a different method from the tool's rectangle clipping. It doesn't import the production tools or use the agent's grid to build its answer. It checks the pinned reference, the receipt, the saved JSON, equality with the submission, the dimensions, every color, and reuse of old run IDs. The score is 1 for a fully valid result and 0 otherwise, and a wrong pixel is reported with its coordinates and expected and actual colors.

## Layout

- `contract.py`, `nanoagent.yaml`: typed schemas and the `nanoagent.plugin/v0001` manifest.
- `src/plugin/`: MCP server, one module per tool, the synthetic scenes and a scripted smoke runner.
- `verifier/`: deterministic standard-library checks with no model, network, randomness, clock or file writes.
- `tests/`: handwritten expectations, all 40 scene, order and background combinations, negative cases and a real MCP stdio session.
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

The smoke runner uses a temporary workspace and a handwritten answer, and prints the input, saved output and verdict. No test calls a model. Dependency installation may use the network; the plugin itself needs none. The runtime command is `uv run --frozen python -m plugin`, and NanoAgent supplies `NANOAGENT_WORKSPACE`. Starting the server directly just waits for MCP messages.

## Limitations

There are four fixed, small synthetic scenes, with no image uploads, file decoding, transparency, antialiasing, rotation or image export. The saved artifact is JSON describing exact pixels. The model decides each cell's color, while the tool handles coordinate clipping. The verifier is independently written but follows the same written rules, so a conceptual mistake could be shared. Run IDs guard against stale artifacts, not a host with full file access.
