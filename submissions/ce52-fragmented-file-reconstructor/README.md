# Fragmented File Reconstructor

An original COMP 480/580 plugin by Charlie Esparza. Given a bounded file size and unordered hex fragments, the agent assembles byte values, identifies missing and conflicting positions, groups them into ranges and saves a report. A complete answer also creates a real binary file. Fixtures and examples are synthetic; no external dataset, credentials or network service is needed.

## Tools

- `pin_fragments` privately snapshots the original input and prior run tokens before the task. It is the reference tool, not available to the task agent.
- `read_fragments` returns only a fresh `run` and the original `task`. It records a receipt. It does not decode, assemble, choose status or compute diagnostic ranges.
- `save_reconstruction` saves the proposal unchanged. If the proposed status is `complete`, it serializes the proposed cells to bytes. Otherwise it removes any binary for that run. It never reconstructs fragments or repairs an incorrect answer.
- `reconstruct-file` uses the agent runner with `read_fragments`, `save_reconstruction`, then framework `submit`.

The agent performs hex-to-byte decoding, overlap reconciliation, missing/conflict classification and contiguous-range grouping. The local smoke and tests use scripted answers; they are not model attempts.

## Exact task rules

Input is `{"size": integer, "fragments": [{"id": string, "offset": integer, "data_hex": string}, ...]}`.

- `size` is 0 through 24 bytes. There are 0 through 8 fragments.
- Fragment IDs are distinct nonempty strings of at most 40 characters. They are labels, never paths. Preserve task fields exactly, including Unicode, spaces and hex letter case.
- `data_hex` contains 0 through 16 bytes represented by even-length hexadecimal, without whitespace. Uppercase and lowercase are accepted. An empty string is allowed and covers nothing.
- `offset` is zero based. Every fragment must fit entirely within `[0, size)`. Empty fragments may have offset `size`. No clipping, wraparound or negative offsets.
- At each byte position, collect every value supplied by the covering fragments. No values means `-1` (missing); one distinct value means that value (0..255); two or more distinct values means `-2` (conflict).
- Repeated equal bytes are agreement, not conflict. Fragment order and majority vote never resolve a disagreement. Never guess missing bytes or fill them with zeros.
- `cells` lists exactly `size` values in byte order.
- `missing` groups every `-1` position into maximal contiguous ranges; `conflicts` does the same for `-2`. Each range is `{"start": inclusive, "end": exclusive}`. Sort ascending and merge adjacent ranges of the same kind. Use `[]` when none.
- Status is `conflict` if any conflict exists, even when there are missing bytes too; otherwise `incomplete` if any byte is missing; otherwise `complete`.
- An empty file is complete, with `cells: []`, empty range lists and a zero-byte binary.

The output fields are `run`, `task`, `status`, `cells`, `missing` and `conflicts`. Copy `run` and `task` from the read result without alteration.

## Artifacts and verification

Paths are relative to the framework-provided `NANOAGENT_WORKSPACE`:

- `reconstructions/<run>.read.json`: original-input receipt.
- `reconstructions/<run>.json`: saved proposal, exactly equal to the submitted report.
- `reconstructions/<run>.bin`: actual proposed bytes, present only for `complete`.

The verifier is deterministic, read-only and standard-library-only. It independently decodes the pinned original fragments and queries all covering values for each position using sets. It groups unresolved positions by a position/index invariant. The scripted test solver instead walks fragments and mutates byte states, then scans for contiguous runs. Handwritten expected cases also guard against the two algorithms sharing a specification mistake.

The task verifier checks the original task, fresh run token, receipt, exact cells, canonical ranges, status, saved report and actual binary contents. A report claiming a successful reconstruction with a missing or wrong binary is rejected. An unresolved reconstruction must not leave a binary. A correct `conflict` or `incomplete` diagnosis is a successful task result, not a failed verifier verdict.

Tool hooks check input structure and faithful persistence. Only the task verifier checks full reconstruction correctness; a save hook accepting an unchanged proposal does not establish that its bytes are correct.

## Layout

`contract.py` and `nanoagent.yaml` declare the tools and task. `src/plugin/` holds the MCP server and tools; `verifier/` holds independent read-only checks. `tests/` contains local unit and MCP integration tests; `ui/` and `product/` contain presentation metadata. `pyproject.toml` and `uv.lock` pin the setup.

## Develop and run

Use Python 3.12+, Git and uv. Run these in the folder containing this README, `pyproject.toml` and `nanoagent.yaml`:

```bash
uv sync --frozen --extra dev
uv run --frozen python -m plugin.smoke
uv run --frozen pytest -q
uv run --frozen ruff check .
uv lock --check
```

The smoke uses a handwritten `ABCDEF` answer and checks its real saved bytes. Tests cover complete files, empty files, zero/255 bytes, gaps, agreeing overlaps, persistent conflicts, fragment permutations, maximal ranges, input limits, Unicode labels, malformed inputs/outputs, changed and missing artifacts, prior runs and a real MCP stdio session. A fixed-seed set of generated tasks compares two independent algorithms. No test contacts an LLM or OpenRouter; dependency setup can use the network.

On Windows with WSL, keep this source folder in Documents if preferred. If virtual-environment installation on `/mnt/c` has failed, use a Linux-side environment:

```bash
mkdir -p "$HOME/.venvs"
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/ce52-fragments"
export UV_CONCURRENT_INSTALLS=1
uv sync --frozen --extra dev
```

Repeat the two exports in each new WSL terminal used for this project. Do not commit the environment. Runtime is `uv run --frozen python -m plugin`; NanoAgent supplies `NANOAGENT_WORKSPACE`. Starting the server directly waits for MCP messages; use the smoke command instead.

## RUSH Lab validation inputs

After installing the plugin, run `reconstruct-file` with these inputs and retain actual model output and verifier verdicts, including failures. These expected results are local checks, not claims of hosted success.

### 1. Tutorial: complete, out-of-order, agreeing overlap

```json
{"size":6,"fragments":[{"id":"tail","offset":3,"data_hex":"444546"},{"id":"head","offset":0,"data_hex":"41424344"}]}
```

Expected: `complete`, cells `[65,66,67,68,69,70]`, no missing/conflict ranges, binary `ABCDEF` (hex `414243444546`).

### 2. Missing span and byte boundaries

```json
{"size":8,"fragments":[{"id":"right","offset":6,"data_hex":"feff"},{"id":"left","offset":0,"data_hex":"0001"}]}
```

Expected: `incomplete`, cells `[0,1,-1,-1,-1,-1,254,255]`, missing `[{"start":2,"end":6}]`, no conflicts and no binary.

### 3. Conflict takes priority over missing

```json
{"size":6,"fragments":[{"id":"first","offset":0,"data_hex":"10111213"},{"id":"second","offset":2,"data_hex":"9913"}]}
```

Expected: `conflict`, cells `[16,17,-2,19,-1,-1]`, missing `[{"start":4,"end":6}]`, conflicts `[{"start":2,"end":3}]`, no binary. Offset 3 agrees even though offset 2 conflicts.

### 4. Empty boundary

```json
{"size":0,"fragments":[]}
```

Expected: `complete`, empty cells and ranges, zero-byte binary.

## Publish and evidence

Use a separate public GitHub repository named `ce52-fragmented-file-reconstructor`. Include source, tests, contracts, verifiers, metadata, `uv.lock`, `.gitignore` and the empty/comment-only `.env`. Exclude `.venv`, caches, generated reports and all credentials. The plugin does not require any API key in its repository. The course model key belongs in RUSH Lab settings.

Submit the repo URL through the marketplace after reviewing the publication terms. Packaging checks do not validate task correctness or model execution. If the platform shows a 502, save the error and relevant redacted log excerpt; do not report a hosted model success until you observe one. UI and publication/update behavior depend on the installed release.

Keep report evidence outside the repository: task inputs, model outputs, local test logs, actual verifier verdicts and any platform failures. The agent can be asked to run the task with the JSON inputs above once the platform can load it.

## Limitations

This is a small, bounded reconstruction benchmark, not filesystem recovery or a large binary-processing system. All input fragments are declared in the task; no files are downloaded. Hex decoding and repeated output can challenge a model, so validate the 24-byte boundary on RUSH Lab when available. Input limits keep output manageable but do not guarantee model success.

Conflict reports identify positions, not an authoritative winner; no checksum or external source exists to choose one. The verifier and tools share the written specification, so conceptual mistakes remain possible despite separate code and handwritten tests. Receipt/prior-run checks prevent ordinary stale-result reuse, not arbitrary host compromise. Desktop integration, hosted behavior and any grading conclusions require separate validation.
