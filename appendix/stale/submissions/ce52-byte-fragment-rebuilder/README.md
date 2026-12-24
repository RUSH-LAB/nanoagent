# Byte Fragment Rebuilder

An original COMP 480/580 plugin by Charlie Esparza. Given a bounded file size and unordered hex fragments, the agent assembles the byte values, finds missing and conflicting positions, groups them into ranges and saves a report. A complete answer also produces a real binary file. Fixtures and examples are synthetic; no external dataset, credentials or network service is needed.

## Tools

- `pin_fragments`: reference tool. Snapshots the original input and any prior run tokens before the task. It is not available to the agent.
- `read_fragments`: returns a fresh `run` token and the original `task`, and records a receipt. It does not decode, assemble, pick a status or compute ranges.
- `save_reconstruction`: saves the proposal unchanged. If the proposed status is `complete`, it also writes the proposed cells as bytes; otherwise it removes any binary for that run. It never reconstructs fragments or fixes a wrong answer.
- Task `reconstruct-file`: agent runner using `read_fragments`, `save_reconstruction`, then the framework's `submit`.

The agent does the hex decoding, overlap reconciliation, missing/conflict classification and range grouping.

## Task rules

Input: `{"size": integer, "fragments": [{"id": string, "offset": integer, "data_hex": string}, ...]}`.

- `size` is 0 to 24 bytes, with 0 to 8 fragments.
- Fragment IDs are distinct nonempty strings of at most 40 characters. They are labels, never paths. Task fields are preserved exactly, including Unicode, spaces and hex letter case.
- `data_hex` is 0 to 16 bytes as even-length hex with no whitespace. Upper and lower case are both accepted. An empty string is allowed and covers nothing.
- `offset` is zero-based. Every fragment must fit entirely inside `[0, size)`; empty fragments may have offset `size`. No clipping, wraparound or negative offsets.
- At each byte position, collect every value supplied by the fragments covering it. No values means `-1` (missing). One distinct value means that value (0..255). Two or more distinct values means `-2` (conflict).
- Equal overlapping bytes are agreement, not conflict. Fragment order and majority vote never resolve a disagreement. Missing bytes are never guessed or zero-filled.
- `cells` lists exactly `size` values in byte order.
- `missing` groups every `-1` position into maximal contiguous ranges, and `conflicts` does the same for `-2`. Each range is `{"start": inclusive, "end": exclusive}`, sorted ascending, with adjacent ranges of the same kind merged. Use `[]` when there are none.
- Status is `conflict` if any conflict exists (even if bytes are also missing), otherwise `incomplete` if any byte is missing, otherwise `complete`.
- An empty file is `complete`, with `cells: []`, empty range lists and a zero-byte binary.

The output fields are `run`, `task`, `status`, `cells`, `missing` and `conflicts`. `run` and `task` are copied unchanged from the read result.

## Examples

**1. Complete, out of order, agreeing overlap**

```json
{"size":6,"fragments":[{"id":"tail","offset":3,"data_hex":"444546"},{"id":"head","offset":0,"data_hex":"41424344"}]}
```

`complete`, cells `[65,66,67,68,69,70]`, no ranges, binary `ABCDEF` (hex `414243444546`).

**2. Missing span and byte boundaries**

```json
{"size":8,"fragments":[{"id":"right","offset":6,"data_hex":"feff"},{"id":"left","offset":0,"data_hex":"0001"}]}
```

`incomplete`, cells `[0,1,-1,-1,-1,-1,254,255]`, missing `[{"start":2,"end":6}]`, no conflicts, no binary.

**3. Conflict takes priority over missing**

```json
{"size":6,"fragments":[{"id":"first","offset":0,"data_hex":"10111213"},{"id":"second","offset":2,"data_hex":"9913"}]}
```

`conflict`, cells `[16,17,-2,19,-1,-1]`, missing `[{"start":4,"end":6}]`, conflicts `[{"start":2,"end":3}]`, no binary. Offset 3 agrees even though offset 2 conflicts.

**4. Empty boundary**

```json
{"size":0,"fragments":[]}
```

`complete`, empty cells and ranges, zero-byte binary.

A correct `conflict` or `incomplete` diagnosis is a successful result, not a failed verdict.

## Artifacts and verification

Paths are relative to the framework-provided `NANOAGENT_WORKSPACE`:

- `reconstructions/<run>.read.json`: receipt of the original input.
- `reconstructions/<run>.json`: the saved proposal, equal to the submitted report.
- `reconstructions/<run>.bin`: the proposed bytes, present only for `complete`.

The verifier is deterministic, read-only and standard-library-only. It decodes the pinned original fragments itself and, for each position, collects the covering values in a set. It groups unresolved positions with a position-minus-index invariant. The scripted test solver takes a different route: it walks the fragments, updates byte states and scans for contiguous runs. Handwritten expected cases guard against both sharing a mistake.

The task verifier checks the original task, a fresh run token, the receipt, exact cells, canonical ranges, status, the saved report and the actual binary contents. A claimed reconstruction with a missing or wrong binary is rejected, and an unresolved result must not leave a binary. Tool-level checks only confirm valid input and faithful saving; only the task verifier judges the reconstruction.

## Layout

- `contract.py`, `nanoagent.yaml`: typed contracts and the manifest.
- `src/plugin/`: MCP server and one module per tool.
- `verifier/`: independent read-only checks.
- `tests/`: unit tests and a real MCP stdio session. They cover complete and empty files, zero and 255 bytes, gaps, agreeing overlaps, persistent conflicts, fragment permutations, maximal ranges, input limits, Unicode labels, malformed inputs and outputs, altered or missing artifacts, prior runs, and fixed-seed generated tasks that compare two independent algorithms.
- `ui/`, `product/`: presentation metadata.

## Run the checks locally

Requires Python 3.12+, Git and uv. From the folder containing `pyproject.toml` and `nanoagent.yaml`:

```bash
uv sync --frozen --extra dev
uv run --frozen python -m plugin.smoke
uv run --frozen pytest -q
uv run --frozen ruff check .
uv lock --check
```

The smoke runner uses a handwritten `ABCDEF` answer and checks the real saved bytes. No test calls a model. Dependency installation may use the network; the plugin itself needs none. The runtime command is `uv run --frozen python -m plugin`, and starting the server directly just waits for MCP messages.

## Limitations

This is a small, bounded reconstruction benchmark, not filesystem recovery. All fragments are declared in the task, and nothing is downloaded. Hex decoding and repeated output can challenge a model, especially near the 24-byte limit. Conflict reports identify positions only; no checksum or outside source exists to pick a winner. The verifier and tools follow the same written spec, so a conceptual mistake could be shared despite separate code and handwritten tests. Prior-run checks guard against stale results, not a host with full file access.
