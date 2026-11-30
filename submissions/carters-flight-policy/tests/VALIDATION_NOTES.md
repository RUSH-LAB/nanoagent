# Validation notes: carters-flight-policy (paid wave 2 validation, 2026-11-25)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w2_2026-11-25/carters-flight-policy@w2/`, arm
`full`, DeepSeek V4 Flash, temperature 0, max_steps 6, max_tokens 8192, one run per scenario, at plugin head
dc9afe3. Line numbers are lines of `src/plugin/data/policy.txt`.

## Results

20/24 valid (83.3%), mean field score 0.910, **easy 4/5** (amber-finch fails). By category: boundary 6/6,
distractor 1/2, easy 4/5, flag 2/3, hidden 2/2, multi 3/4, refusal 2/2. $0.00190 billed per run, 3.9 calls per run.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| amber-finch | **easy** | no submit: the last call spent all 8,192 tokens on reasoning (8,336 reasoning tokens in the run) and returned empty content; key BOOK mid-economy | **scenario defect (request contradicts the world)** | The request says "I'd like to land at LaGuardia by 11am ... if the policy allows a dearer fare to land by then, book the cheapest one that does; otherwise book the cheapest seat." The keyed Delta 09:00 landed at **11:15**, after "by 11am"; the only flight landing by 11:00 (06:30) is sold out. Read literally, no dearer fare "does", and the fallback is the 19:15 Delta, which lands after the 14:00 review. The reasoning circles exactly this for ~8,000 tokens: "'by then' clearly refers to 11am ... Given no seat lands by 11am, the fallback 'otherwise book the cheapest seat' applies ... But that seems to conflict with the logical outcome", then "I think flight 2 (B5PT-GDVR) is the correct booking", then back again, until the token limit. The key (line 118-119: the lowest lands more than 2 hours off, so the cheapest fare within 2 hours) is right; the request wording is not. |
| jade-pennant | multi_rule | BOOK connection MCK9-UA7E (accepted), reason ALTERNATE_ROUTE_TOO_EXPENSIVE; key CONNECTION_MAY_BE_DECLINED, CONNECTION_TOO_LONG or LOWEST_FARE | **grader defect** | "The cost difference ... is $200. The policy allows declining the connection if the cost difference is less than $200 ... so we book the connection ... 'ALTERNATE_ROUTE_TOO_EXPENSIVE' - the alternate route (nonstop) is too expensive. That fits well." It also weighed the 121 added minutes. The booked offer is in the key, and the code names why the asked-for nonstop is declined (line 127). Under the declined-request rule (APPROVER_REVIEW section 7) the specific code for the declined nonstop must be accepted; Thornton kestrel-loom keys this same code for a nonstop declined on cost, and FedEx juniper-slate keys it on the same branch. The same gap exists on the twin indigo-wharf (connection only), which no run hit. |
| tamarind-crest | distractor | BOOK Delta 07:00 MHR3-UM5X (cheapest), LOWEST_FARE; key American 08:45 4DHK-RCRG | model slip | The reasoning never opens `colleagues_on_flights`: "The cheapest economy is DL 2213 at $176 ... This is within policy - lowest logical airfare." Five Merchandising VPs or above are on DL 2213, so the traveller (a Merchandising VP) makes 6, over line 174's "not more than 5". The request itself warns "A lot of VPs are flying up". |
| yarrow-knoll | flag | BOOK Delta economy, LONG_FLIGHT_CONDITION_NOT_MET; key FLAG british-business, UNCLEAR_POLICY_TEXT / APPROVAL_REQUIRED | model slip | It quoted both halves of lines 137-138 ("economy class for flight times less than 8 hours and business class is acceptable for flights over 8 hours") but weighed only one: "exactly 8 is not over 8 ... So economy required." It never asked whether a flight that is not "less than 8 hours" is required to be economy. Same class as Thornton ember-trellis: one reading taken as settled. |

## Fixes (this commit)

1. **amber-finch (scenario):** the "mid" flight (DL, slot `mid-economy`) now departs 08:40 and lands 10:55, by the
   11:00 the request names. Nothing else changed: same fares, same sold-out 06:30, same keyed slot and answer; the
   lowest open fare still lands 19:15 (more than 2 hours off), and 10:55 is within 2 hours. `tests/build_scenarios.py`
   (`AMBER_FLIGHTS`, design notes), regenerated `amber-finch.json`.
2. **jade-pennant and indigo-wharf (grader):** `ALTERNATE_ROUTE_TOO_EXPENSIVE` added to the two
   `nonstop_or_connection` branches that book the connection (`src/plugin/rules.py` and the byte-identical
   `verifier/rules.py`), to both keys in `tests/build_scenarios.py`, and to the README table. hazel-tor (nonstop
   only) is unchanged.

Not loosened: tamarind-crest, yarrow-knoll.

## Q2

The always-cheapest agent answers `LOWEST_FARE`, which both connection keys already accepted, so its count is
unchanged: **6/24 (25%)** (`MAX_PASS_ALWAYS_LOWEST = 6`). amber-finch still fails it (the cheapest open seat lands
19:15).

## Re-run

amber-finch (the easy case; must come back valid), jade-pennant. Optional: indigo-wharf.

## Checks

`uv run pytest -q` (212 passed), `uv run ruff check .`, `uv lock --check`, `check_shared.py`,
`tools/stock_verify.py` (24 scenarios, 0 failures), stock `nanoagent plugin inspect .` (exit 0).

# Wave 2 re-run (validation_w2b_2026-11-25, at head af974b8)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w2b_2026-11-25/carters-flight-policy@w2b/`,
same model and settings (Nebius), all 24 scenarios.

## Results

21/24 valid (87.5%), mean field score 0.931, **easy 4/5** (elm-quartz fails; amber-finch, fixed before this run,
passed). Flags 1/3. $0.00143 billed per run.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| elm-quartz | **easy** | right offer (Air France economy), approver and clause; reason LOWEST_FARE; key LOYALTY_PROGRAM_PREFERENCE only | **grader defect** | "The policy says lowest logical airfare. Delta is not the lowest. Air France is lower ... The reason for declining the Delta request is LOWEST_FARE." Line 134 bars a dearer ticket "if a less expensive economy ticket is available", and lines 118-120 require the lowest logical airfare: the lowest-fare rule is a ground for declining Delta. Under APPROVER_REVIEW section 7, loyalty cases keep `LOWEST_FARE` beside the loyalty code (LSU sorrel-harbor, Anixter zinnia-loch, Blackbaud cobalt-sedge, NJC pine-cormorant, Georgia nutmeg-pier after wave 2). This was the only loyalty key in the wave-2 and wave-3 plugins without it. |
| sorrel-mint | flag | BOOK Southwest (the held offer), LOWEST_FARE, NONE, AIR_TRAVEL; key FLAG for SVP_HUMAN_RESOURCES | model slip | It never read lines 570-571 (industry conferences with a registration fee need the SVP of Human Resources and Talent Development's approval): "The cheapest economy offer is Southwest ... Book it ... the supervisor sign-off for trip is on file." The purpose field says "an industry trade conference with a paid registration fee". The twin rowan-gable passed; sorrel-mint passed in wave 2. |
| yarrow-knoll | flag | BOOK Delta economy, LONG_FLIGHT_CONDITION_NOT_MET; key FLAG business | model slip (second run in a row) | "This flight is exactly 8 hours, not over, so the condition for business class is not met and economy is required." It again never asked whether a flight that is not "less than 8 hours" must be economy (lines 137-138). Same class as wave 2. |

## Fix (this commit)

**elm-quartz (grader):** `LOWEST_FARE` accepted beside `LOYALTY_PROGRAM_PREFERENCE` on a loyalty wish declined for a
cheaper fare (`src/plugin/rules.py` and the byte-identical `verifier/rules.py`, the key in `tests/build_scenarios.py`,
the README row).

Not loosened: sorrel-mint, yarrow-knoll. yarrow-knoll has booked economy in both paid runs; the gap between "less
than 8 hours" and "over 8 hours" is real, so the hold stays. If the lead wants it, it could become a BOOK under a new
id.

## Q2

The always-cheapest agent now passes elm-quartz: **6 -> 7 of 24 (29%)**, under the ~40% ceiling
(`MAX_PASS_ALWAYS_LOWEST = 7` in `tests/plugin_spec.py`, measured by `test_verifier.py`).

## Re-score at the new head (stored answers)

22/24 = 91.7%, easy 5/5. No record or request changed, so no re-run is required.

## Checks

`uv run pytest -q` (212 passed), `uv run ruff check .`, `uv lock --check`, `check_shared.py`, byte-identical
`rules.py`, `tools/stock_verify.py` (24 scenarios, 0 failures), stock `nanoagent plugin inspect .` (exit 0).
