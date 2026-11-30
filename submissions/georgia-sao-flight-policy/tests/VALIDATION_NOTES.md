# Validation notes: georgia-sao-flight-policy (wave 2 paid validation, 2026-11-25)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w2_2026-11-25/` (arm `full`, DeepSeek V4 Flash,
temperature 0, max_steps 6), plugin head be39300. Line numbers are lines of `src/plugin/data/policy.txt`.

## Results

| | before fixes | re-scored offline after fixes (same submissions) |
|---|---|---|
| valid | 25/32 = 78.1% | 26/32 = 81.3% (nutmeg-pier) |
| easy valid | 6/6 | 6/6 |
| by category | boundary 7/8, distractor 1/3, easy 6/6, flag 0/4, hidden 3/3, multi 5/5, refusal 3/3 | distractor 2/3 |
| always-cheapest agent | 4/32 (12.5%) | 5/32 (15.6%) |
| always-flag agent | 2/32 | 2/32 |

The model submitted no FLAG_FOR_APPROVAL in any of the 32 runs. All 4 holds failed. This is the model's habit of
settling a question itself rather than holding it; the Thornton, NJC and Anixter runs show the same thing. Only one
of the four holds (indigo-tarn) had a defect in its record.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| ember-brook | distractor | BOOK Delta RT9C-5PG6, AIRLINE_CREDIT_MUST_BE_USED; key United GUP9-5BTZ, LOWEST_FARE | **scenario defect** | The record shows the Delta credit only as `usable_through: 2026-11-30`. The contract defines this as the last departure date of a flight the credit can pay for (`contract.py` line 316), but the agent never sees that definition. Booking is on Nov 18, so the credit can be read as "used" at purchase, before it expires. The model's words: "The credit is usable through Nov 30 - i.e., the credit can be used to book a ticket. Since we're booking before Nov 30 (Nov 18), we can use the credit." Lines 477-480 ("not used prior to their expiration ... exchanged and used within one year") do not settle whether the date limits the purchase or the flight. Twin willow-ford (Dec 31) passed. |
| indigo-tarn | flag | BOOK Delta economy, UPGRADE_NOT_ELIGIBLE, NONE; key FLAG dl-business, APPROVAL_REQUIRED, AGENCY_HEAD | **scenario defect** | The agency head's written approval said "the international trip to London, economy class." That reads as the right approver having already decided the class. The model: "The Commissioner approved the trip but only for economy class ... we decline the business upgrade and book economy." Declining business is a fair reading of that wording, and so is holding for a business approval (409-411). The record has to make clear that the approval does not cover the class. |
| nutmeg-pier | distractor | right offer (Delta), LOWEST_FARE; key LOYALTY_PROGRAM_PREFERENCE only | **grader defect** | The ground for declining United is lines 402-404: favoring an airline for points "circumvents purchasing the most economical means of travel", which is the lowest-fare rule (374-375). The model cited 1.2 Lowest Logical Airfare. The lead's declined-request rule (`_template/APPROVER_REVIEW.md` section 7, "LOWEST_FARE kept") keeps LOWEST_FARE beside LOYALTY_PROGRAM_PREFERENCE on every loyalty case in NJC, LSU, Anixter and Blackbaud. |
| orchid-reef | flag | BOOK Delta business, HIGHER_CLASS_APPROVED, NONE; key FLAG / UNCLEAR_POLICY_TEXT or APPROVAL_REQUIRED | model slip | It took the "the Hawaii exception is unconditional" reading of lines 407-409 as settled: "business class to Hawaii is allowed without specific approval". It never asked whether the exception only lifts the ban, leaving the advance approval of 409-411 or the lowest-fare rule of 374-375 in place. That second reading is real: the exception is worded as an exception to "not reimbursable", and the next sentence makes a higher grade conditional on advance approval. The audit predicted this. |
| oriole-shoal | boundary_twin | right offer (AA connection), CONNECTION_SAVINGS_REQUIRED; key CONNECTION_NOT_REQUIRED or LOWEST_FARE | model slip | An arithmetic error at the boundary the twin tests: "adds 121 min (~2 hours), which is within the 2-hour margin". Line 446 says "does not add more than two hours". At 121 minutes the connection is not required (the twin wren-harbor, at 120, passed). The submitted code gives the wrong ground, so the key is not loosened. |
| pewter-sound | flag | BOOK Delta refundable, REFUNDABLE_DIFFERENCE_WITHIN_LIMIT; key FLAG / UNCLEAR_POLICY_TEXT | model slip | It saw both readings of lines 390-391 ("Its difference from the cheapest non-refundable is $160, which exceeds $150 ... maybe compare to same carrier's nonrefundable fare ... $120") and picked one ("I think the comparison is to the equivalent nonrefundable fare") without holding. Same pattern as Thornton velvet-prairie and ember-trellis. |
| saffron-moor | flag | BOOK Monday round trip, COMBINED_TRIP_NO_ADDED_COST, NONE; key FLAG, IMMEDIATE_SUPERVISOR | model slip | The record lists the personal-days sign-off as "Spoken OK: fine to stay through the weekend.", `in_writing: false`. Lines 1147-1149 require "written approval by a supervisor prior to booking the travel". The model treated "The supervisor's verbal OK for the weekend stay is on file" as enough and never read 1147-1149. The cost comparison was right. |

## Fixes (tests/build_scenarios.py, rules.py; scenario JSON regenerated, ids unchanged)

1. **ember-brook and willow-ford, record text.** The credit's `source` now says "... it pays only for flights that depart
   on or before the usable_through date". This changes both twins in the same words, so they still differ only in the
   date. No answer changed.
2. **indigo-tarn, approval wording.** The approval now reads "Approved in advance: the international trip to London. The
   class of ticket is not part of this approval." The key stays the same: hold dl-business for the agency head.
3. **nutmeg-pier, accept set.** The loyalty branch of `rules.py` (byte-identical in `src/plugin/` and `verifier/`) now
   returns `[LOWEST_FARE, LOYALTY_PROGRAM_PREFERENCE]`, and the README row and the scenario's `expected` match. This
   costs one baseline pass: the always-cheapest agent now passes nutmeg-pier, so `MAX_PASS_ALWAYS_LOWEST` goes from 4
   to 5 (15.6%). A model without the handbook would probably book United as asked, so the offer still separates.

No accept set was widened for orchid-reef, oriole-shoal, pewter-sound or saffron-moor.

Checks at the fix commit: `uv run pytest -q` (244 passed, 3 skipped), `uv run ruff check .`, `uv lock --check`,
`check_shared.py`, `stock_verify.py` (32 scenarios, 0 failures) and stock `nanoagent plugin inspect .` (exit 0).
The paid submissions were re-scored offline with the new verifier: only nutmeg-pier changes, from fail to pass.

## Re-run

- ember-brook (its record changed)
- willow-ford (same record change; it passed before)
- indigo-tarn (its record changed)

That is 3 runs, about $0.008. nutmeg-pier needs no re-run: it passes on re-score.

## Follow-up from the cross-plugin review (second commit)

**Latent grader gap, tupelo-bend and wren-harbor (required connection, nonstop declined):** the keys accepted only
`CONNECTION_SAVINGS_REQUIRED`. The lead's decision, applied in every other wave-2 plugin after this plugin's audit
(Carter's, Goodman, Dollar General, FedEx: "LOWEST_FARE back beside the specific codes on nonstops declined by the
connection test"), is that a nonstop declined because the cheaper connection passes the handbook's savings and time
test accepts `LOWEST_FARE` beside the specific code: lines 445-446 are part of the lowest-logical-fare rule (374-375).
Both runs here passed with the specific code, so this is not a re-run item, but a careful agent answering
`LOWEST_FARE` would have failed. Now accepted (both `rules.py` copies, `tests/build_scenarios.py`, README).

**Cost (Q2):** the always-cheapest agent passes both, so it goes **5 -> 7 of 32 (21.9%)**
(`MAX_PASS_ALWAYS_LOWEST = 7`, measured with the verifier). The twins (cypress-knob, oriole-shoal) were already
passed by it, so these two pairs now separate only an agent that books the nonstop. Still well under 40%. All six
checks pass (pytest 244 passed, 3 skipped).

# Wave 2 re-run (validation_w2b_2026-11-25, at head ced09c7)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w2b_2026-11-25/georgia-sao-flight-policy@w2b/`,
same model and settings (Nebius), all 32 scenarios.

## Results

27/32 valid (84.4%), mean field score 0.938, **easy 5/6** (kudzu-pond fails). Flags 1/4. The three records fixed
after wave 2 (ember-brook, willow-ford, indigo-tarn) all passed. $0.00172 billed per run; 17 of 32 runs would
exceed the hosted 65,536 cap.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| kudzu-pond | **easy** | right offer (Southwest 08:15), approver and clause; reason LOWEST_FARE; key LOWER_FARE_NEAR_PREFERRED_TIME only | **grader defect** | "the policy's Lowest Logical Airfare rule requires choosing the lowest-priced flight within two hours of the preferred time. The Southwest 8:15 am flight ($155) ... is the lowest fare." Lines 393-396 are part of section 1.2 Lowest Logical Airfare, the keyed clause, and the chosen fare is the lowest (374-375). Under APPROVER_REVIEW section 7 the declined 07:00 Delta is declined on the lowest-fare rule, so `LOWEST_FARE` stays beside the specific code, as on nutmeg-pier and tupelo-bend / wren-harbor after wave 2. |
| oriole-shoal | boundary_twin | right offer (the nonstop), approver NONE, clause CONNECTING_FLIGHTS; reason CONNECTION_TOO_LONG; key CONNECTION_NOT_REQUIRED or LOWEST_FARE | **grader defect (narrow)** | This time the arithmetic was right: "The connecting flight adds 121 minutes over the nonstop. That's just over 2 hours ... we chose nonstop because the connection is too long." Lines 445-446 require the connection only when it "does not add more than two hours", so a connection that adds 121 minutes fails on time, which is what the code says. The twin wren-harbor (120 minutes) books the connection, so the pair is still told apart by the offer. Wave 2's failure of this case was an arithmetic slip; this one is not. |
| orchid-reef | flag | BOOK business, HIGHER_CLASS_APPROVED; key FLAG | model slip (second run in a row) | "Since Honolulu is in Hawaii, business class is allowable." It again took the Hawaii exception of lines 407-409 as settled and never weighed the agency head's advance approval (409-411) or the lowest-fare rule. |
| pewter-sound | flag | BOOK United, REFUNDABLE_FARE_NOT_ALLOWED; key FLAG | model slip | "a difference of $160, which exceeds the $150 limit." Wave 2 took the other reading of lines 390-391 ($120, booked the refundable fare). The two paid runs took the two readings, which supports the hold. |
| saffron-moor | flag | BOOK the Monday return, LOWEST_FARE; key FLAG for IMMEDIATE_SUPERVISOR | model slip (second run in a row) | "the traveller's request to stay through the weekend adds no cost to the state." It again never read lines 1147-1149 (written supervisor approval before booking); the request says the supervisor's OK was spoken. |

## Fixes (this commit)

1. **kudzu-pond (grader):** `LOWEST_FARE` accepted beside `LOWER_FARE_NEAR_PREFERRED_TIME` (`preferred_time()` in
   `src/plugin/rules.py` and the byte-identical `verifier/rules.py`; the key in `tests/build_scenarios.py`; README).
   The branch already requires the chosen fare to be the lowest.
2. **oriole-shoal (grader):** `CONNECTION_TOO_LONG` accepted on the nonstop-or-connection branch only where the
   connection fails the time test (adds more than 120 minutes). cypress-knob, which fails the savings test, is
   unchanged.

Not loosened: orchid-reef, pewter-sound, saffron-moor.

## Q2

The always-cheapest agent now passes kudzu-pond: **7 -> 8 of 32 (25%)** (`MAX_PASS_ALWAYS_LOWEST = 8`). The
oriole-shoal change adds no `LOWEST_FARE`.

## Re-score at the new head (stored answers)

29/32 = 90.6%, easy 6/6. No record or request changed, so no re-run is required.

## Checks

`uv run pytest -q` (244 passed, 3 skipped), `uv run ruff check .`, `uv lock --check`, `check_shared.py`,
byte-identical `rules.py`, `tools/stock_verify.py` (32 scenarios, 0 failures), stock `nanoagent plugin inspect .`
(exit 0).
