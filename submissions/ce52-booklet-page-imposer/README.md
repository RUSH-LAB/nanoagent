# Booklet Page Imposer

An original COMP 480/580 plugin by Charlie Esparza. It turns uniquely named pages in reading order into front/back sheet assignments for one explicitly defined folded-booklet convention. The output is a saved JSON printing plan; no PDF editing, printer or external data is involved.

## Tools

- `pin_document`: reference tool. Pins the original task and any pre-existing run IDs. It is not available to the agent.
- `read_layout`: pads the page list with `__BLANK__` to a multiple of four and returns `padded_pages` and `sheet_count`. It computes no layout and returns no positions.
- `save_booklet`: saves the agent's sheet assignments exactly as supplied, including incorrect ones, to `booklets/<run>.json` inside `NANOAGENT_WORKSPACE`.
- Task `impose-booklet`: agent runner using `read_layout`, `save_booklet` and the framework's `submit`. Reference: `pin_document`.

## Task rules

**Input.** `pages` is a list of 0 to 32 unique, nonempty strings of at most 40 characters. Whitespace-only IDs and the reserved `__BLANK__` are invalid. Other whitespace, case and Unicode are preserved exactly, IDs are compared case-sensitively, and nothing is sorted.

**Padding.** `__BLANK__` is appended until the page count is a multiple of four. An empty document stays empty and has zero sheets.

**Fold rule.** One logical left-bound convention, with sheets listed from the outside in and numbered from 1. For each sheet the agent takes four IDs from the remaining padded list in this order: `front_left` is the last remaining ID, `front_right` the first, `back_left` the next first and `back_right` the next last. It then repeats with what is left.

For eight pages, sheet 1 has front [p8, p1] and back [p2, p7], and sheet 2 has front [p6, p3] and back [p4, p5]. Rotation, other binding directions, printer duplex settings, multiple signatures and physical printing are out of scope.

## Examples

```json
{"pages":["p1","p2","p3","p4","p5","p6","p7","p8"]}
```

| Sheet | Front left | Front right | Back left | Back right |
|---|---|---|---|---|
| 1 | p8 | p1 | p2 | p7 |
| 2 | p6 | p3 | p4 | p5 |

```json
{"pages":["a","b","c","d","e","f"]}
```

Sheet 1: front [`__BLANK__`, a], back [b, `__BLANK__`]. Sheet 2: front [f, c], back [d, e].

```json
{"pages":["only-page"]}
```

One sheet: front [`__BLANK__`, only-page], back [`__BLANK__`, `__BLANK__`].

```json
{"pages":[]}
```

No sheets (`sheets: []`).

## Verification

The verifier applies the same end-peeling rule to the original pages with its own code, then checks the pinned input, the receipt, equality of the saved and submitted plans, the sheet count and order, and every page slot. A wrong placement is reported with its sheet, slot, and expected and actual values. The result is all-or-nothing: score 1 or 0. The tests also check the verifier against handwritten plans and a separate index-arithmetic fold in `tests/helpers.py`.

## Layout

- `contract.py`, `nanoagent.yaml`: typed contracts and the `nanoagent.plugin/v0001` manifest.
- `src/plugin/`: MCP server, one module per tool, example page lists in `src/plugin/data/` and a scripted smoke runner.
- `verifier/`: pure standard-library checks with no network, model, clock, randomness or file writes.
- `tests/`: handwritten plans, every supported page count, simulated agent mistakes (reading-order fill, swapped sides, inside-out numbering, misplaced blanks, off-by-one), exact-ID copying, negative cases and a real MCP stdio session.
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

The smoke runner uses a handwritten eight-page answer in a temporary workspace and prints the input, saved result and verdict. No test calls a model. Dependency installation may use the network; the plugin itself needs none. The runtime command is `uv run --frozen python -m plugin`, and NanoAgent supplies `NANOAGENT_WORKSPACE`. Starting the server directly just waits for MCP messages.

## Limitations

This task verifies exact assignments under one convention, not physical print output. The agent applies a stated fold rule to a padded list and copies IDs exactly; the rule and a worked example are in the task instructions, and the tool does the padding and sheet count. Longer documents (up to 32 pages, eight sheets) mean more copying, so a model slip is more likely. There is no PDF or image generation, paper size, rotation or duplex configuration. The oracle follows the same written spec as the tools, so a conceptual mistake could be shared. Run IDs detect ordinary stale reuse, not a host with full file access.
