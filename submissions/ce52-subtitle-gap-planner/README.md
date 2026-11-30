# Subtitle Gap Planner

An original COMP 480/580 plugin by Charlie Esparza. The agent repairs the timing of a small synthetic subtitle file: every cue is shifted and clipped to the video, a minimum gap is enforced between cues, and any cue left with no time is dropped. A deterministic verifier checks both the submitted cues and the saved JSON artifact. The fixture text is invented; no video, external data or credentials are involved.

## Tools

- `pin_case`: reference tool. Pins the original cues, the task and any pre-existing run IDs before the agent starts. It is not available to the agent.
- `read_cues`: reads the original cues, shifts and clips both endpoints, and saves a receipt for the run. It does not apply the overlap or gap rules.
- `save_repair`: saves the agent's retained cues and dropped IDs to `reports/<run>.json` in the framework-provided workspace, exactly as supplied. It does not correct mistakes.
- Task `repair-timeline`: agent runner that uses `read_cues` and `save_repair`, then the framework's `submit`. Reference: `pin_case`.

## Task rules

Input: `case_id` (`tutorial`, `overlap`, `edges` or `empty`), `offset_ms` (integer, -60000 to 60000), `duration_ms` (1 to 120000) and `gap_ms` (0 to 5000). All times are integer milliseconds. Cues keep their original order; nothing is sorted by time.

For each cue, in order:

1. Add the offset to both endpoints and clip both to `[0, duration_ms]`. `read_cues` has already done this, so the agent must not shift or clip again.
2. If an earlier cue was retained, raise this cue's start to at least that cue's end plus `gap_ms`. The end is never changed, and the adjusted start is not clipped again.
3. Keep the cue only if its start is strictly less than its end. Otherwise drop it. A dropped cue does not update the previous retained end.

The first retained cue has no leading gap requirement. IDs and text are copied exactly, and both output lists keep the original order. An adjusted start can exceed the video duration; that cue is simply dropped.

Worked example with `gap_ms` 100: candidates `a` 0..900, `b` 700..1000 and `c` 850..1800 give `a` 0..900 and `c` 1000..1800. `b` is dropped because its adjusted start (1000) equals its end, and dropping it does not move the previous end.

## Examples

```json
{"case_id":"tutorial","offset_ms":-1500,"duration_ms":10000,"gap_ms":0}
```

Keep `s2` at 0..1500 and `s3` at 7500..10000, with their original text. Drop `s1`.

```json
{"case_id":"overlap","offset_ms":0,"duration_ms":10000,"gap_ms":100}
```

Keep `a` at 0..900, `c` at 1000..1800, `e` at 2100..3100 and `f` at 3200..4500. Drop `b` and `d`.

## Verification

The verifier works from the pinned original cues, not from the agent's answer. It recomputes the expected retained cues and dropped IDs with its own code (no production tool imports), checks the read receipt, requires the saved artifact to equal the submission, and rejects run IDs that existed before the task. The score is 1 for a fully valid result and 0 otherwise.

## Layout

- `contract.py`, `nanoagent.yaml`: typed contracts and the `nanoagent.plugin/v0001` manifest.
- `src/plugin/`: MCP server, one module per tool, the synthetic fixtures and a scripted smoke runner.
- `verifier/`: deterministic standard-library checks with no network, model, clock, randomness or file writes.
- `tests/`: contract round-trips, incorrect, missing, malformed and boundary cases, and a real MCP stdio session.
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

The smoke runner uses a temporary workspace and a handwritten correct answer, then prints the verifier's verdict. No test calls a model. Dependency installation may use the network; the plugin itself needs none. The runtime command is `uv run --frozen python -m plugin`, and NanoAgent supplies `NANOAGENT_WORKSPACE`. Starting the server directly just waits for MCP messages, so use the smoke command instead.

## Limitations

This is a bounded selection and sequential-arithmetic task over four synthetic fixtures, not audio alignment. The saved artifact is JSON, not SRT, and there is no video playback or translation. The tool does the shifting and clipping; the agent does the gap adjustment and drop decisions, so small integer slips are possible. The verifier shares no timing code with the tools, but both follow the same written rules, so a mistake in the spec could be shared. Prior-run checks guard against stale results, not a host with full file access.
