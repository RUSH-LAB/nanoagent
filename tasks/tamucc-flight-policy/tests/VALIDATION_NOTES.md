# Validation notes: tamucc-flight-policy (paid wave 3 validation, 2026-11-25)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w3_2026-11-25/tamucc-flight-policy@w3/`, arm
`full`, DeepSeek V4 Flash (Nebius), temperature 0, max_steps 6, max_tokens 8192, one run per scenario, at plugin
head 3cfc38b. Line numbers are lines of `src/plugin/data/policy.txt`.

## Results

23/24 valid (95.8%), mean field score 0.979, **easy 5/5**. By category: boundary_twin 6/6, distractor 2/2, easy 5/5, flag 2/3, hidden_clause 2/2, multi_rule 4/4, refusal 2/2.
$0.00152 billed per run, 15,295 prompt tokens per call, 3.96 calls per run;
0 of 24 runs would exceed the hosted 65,536 cap.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| yucca-glen | flag | BOOK United business, PREMIUM_CABIN_APPROVED; key FLAG | model slip | "This aligns with the handbook's Air Transportation section permitting Business/First Class when approved by the appropriate Vice President." It never weighed lines 495-496 ("These additional charges may not be allowable on sponsored research accounts") or lines 207-209 (sponsored travel follows the award's most restrictive guidelines) for a trip on a federal grant. The twins cedar-wren and juniper-reef passed. |

## Fixes

None. The one failure is a model slip; no key was widened and no record changed.

## Q2

Unchanged: the always-cheapest agent passes **9/24 (38%)**.

## Re-score at the head (stored answers)

23/24 (no key changed). No re-run is required.

## Checks (at the notes commit)

`uv run pytest -q` (196 passed, 3 skipped), `uv run ruff check .`, `uv lock --check`, `check_shared.py`, byte-identical `rules.py`,
`tools/stock_verify.py` (0 failures), stock `nanoagent plugin inspect .` (exit 0).
