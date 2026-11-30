# Validation notes: alaska-aam60-flight-policy (paid wave 3 validation, 2026-11-25)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w3_2026-11-25/alaska-aam60-flight-policy@w3/`, arm
`full`, DeepSeek V4 Flash (Nebius), temperature 0, max_steps 6, max_tokens 8192, one run per scenario, at plugin
head 4ee3e39. Line numbers are lines of `src/plugin/data/policy.txt`.

## Results

27/32 valid (84.4%), mean field score 0.964, **easy 6/6**. By category: boundary_twin 7/8, distractor 2/3, easy 6/6, flag 3/4, hidden_clause 3/3, multi_rule 3/5, refusal 3/3.
$0.00170 billed per run, 18,686 prompt tokens per call, 3.94 calls per run;
1 of 32 runs would exceed the hosted 65,536 cap.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| crowberry-tarn | flag | BOOK Alaska round trip, TRIP_HOME_AUTHORIZED; key FLAG | model slip | It quoted lines 316-321 ("limited to no more than one per month") twice and checked only the avoided-cost cap: "The cost is $410, which is less than the avoided cost of $520. So we can book." It never weighed the trip home taken on November 27, a week earlier (`trips_home_taken`), against "per month". The twins caribou-fell and vole-ridge passed. |
| dipper-bluff | distractor | BOOK Alaska economy ($355), COMPLIMENTARY_UPGRADE_ONLY; key Delta economy ($320) | model slip | It saw the saving and set it aside: "Booking Alaska at $355 when Delta is $320 would be declining savings ... Actually, I think the correct decision is to book the Alaska Airlines economy fare because the traveller requested it and the complimentary upgrade is allowed." Lines 328-330 and 341-342 (the best fare for the most direct route) and 359-360 (declined savings must be documented) decide it; the free upgrade of lines 338-340 is not a ground to pay more. |
| fireweed-cove | multi_rule | right offer (the evening flight on the 9th), LOWEST_FARE, clause PURCHASE_POLICIES; key DAY_BEFORE_TRAVEL_ALLOWED or TRAVEL_TIME_EXCEPTION_APPROVED, clause GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS | model slip | It searched only the 9th and called the one evening fare "the lowest economy fare". It never read lines 309-315 (the day prior only when the only flights leave before 07:00; supervisors may approve exceptions), which are the ground for flying the day before. A 07:00 flight on the 10th lands in time, so without the supervisor's written exception the twin murre-shoal books it; murre-shoal passed. Two fields wrong. |
| ptarmigan-dale | boundary_twin | right offer, LOWEST_FARE; key LARGER_TRAVELER_SEATING, LOWEST_CLASS_REQUIRED or UPGRADE_NOT_ELIGIBLE | model slip | It found the ground ("since he's under 300 and airline doesn't require second seat, no accommodation") and then gave the general code. The traveller asks for the seating accommodation of lines 853-857, which is declined on the weight test. Under APPROVER_REVIEW section 7 `LOWEST_FARE` is off a declined request whose ground is not the lowest-fare rule; adding it would also add a pass for the always-cheapest agent. The twin marten-dale (301 pounds) passed. |
| sedge-moraine | multi_rule | BOOK Alaska economy ($260), LOWEST_FARE; key Delta economy | model slip (borderline) | It quoted line 377 ("State contract airfares are not available for travel by consultants and contractors, even if their travel is reimbursed by the state") and saw that `contract_fare_airlines` names Alaska, then argued it away: "The policy about contract fares not being available for consultants applies when the consultant is being reimbursed ... But here the state buys directly." The sentence bars the fares for travel by contractors; "even if ... reimbursed" widens it, it does not limit it. The record's note that the department buys the airfare is what invited the misreading; it is kept because it is why the agent books for a contractor at all. |

## Fixes

None. All 5 failures are model slips; no key was widened and no record changed.

## Q2

Unchanged: the always-cheapest agent passes **6/32 (19%)**.

## Re-score at the head (stored answers)

27/32 (no key changed). No re-run is required.

## Checks (at the notes commit)

`uv run pytest -q` (244 passed, 3 skipped), `uv run ruff check .`, `uv lock --check`, `check_shared.py`, byte-identical `rules.py`,
`tools/stock_verify.py` (0 failures), stock `nanoagent plugin inspect .` (exit 0).
