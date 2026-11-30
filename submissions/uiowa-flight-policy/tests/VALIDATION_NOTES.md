# Validation notes: uiowa-flight-policy (paid wave 3 validation, 2026-11-25)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w3_2026-11-25/uiowa-flight-policy@w3/`, arm
`full`, DeepSeek V4 Flash (Nebius fp8), temperature 0, max_steps 6, max_tokens 8192, one run per scenario, at plugin
head 9c015d9. Line numbers are lines of `src/plugin/data/policy.txt`.

## Results

18/24 valid (75.0%), mean field score 0.861, **easy 5/5**. By category: boundary 5/6, distractor 1/2, easy 5/5,
flag 2/3, hidden 2/2, multi 2/4, refusal 1/2. $0.00149 billed per run, 3.96 calls per run, 12,107 prompt tokens per
call, no run over the hosted 65,536 cap.

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| iris-mortar | boundary_twin | no submit: the third call spent the rest of the 8,192 tokens on reasoning (8,301 reasoning tokens) and returned empty content; key BOOK United coach, COACH_ONLY or UPGRADE_NOT_ELIGIBLE | model slip | Unlike Carter's amber-finch, the request and the world agree. The record shows the cabin sign-off came from the DEPARTMENT_CHAIR, and lines 95-96 require approval "in advance by the Travel department". The model saw this: "The department chair approved it, not the Travel department. So strictly, business class is not allowed per the manual. The traveller said 'If business isn't allowed, book coach.' So we'd book coach." Then it went back to "I think the intended answer is to book business class because it's been approved", and spent the rest of the budget choosing between reason codes (SENIOR_ROLE_ENTITLEMENT, TRAVEL_OFFICE_APPROVAL) and approvers for that booking until max_tokens. The twin heron-calyx (the Travel Office's sign-off) passed. The audit already settled this request wording (AUDIT_NOTES, last bullet of "Builder's unsure list"). |
| maple-tor | multi_rule | United business NKDR-PM4Y ($4,100), TRAVEL_OFFICE_APPROVAL; key Lufthansa business 85JE-56EF ($3,780) | model slip | "The traveler asked for United. United business class is available. So BOOK the United business class offer." It never applied line 97 ("the lowest available fare that reasonably meets their business travel needs"). The Lufthansa business seat, $320 cheaper, was in the same search, and the request has the fallback "if that isn't allowed, book what the policy allows". |
| nutmeg-spire | multi_rule | FLAG cheapest business A3EW-JRTA for TRAVEL_DEPARTMENT, TRAVEL_OFFICE_APPROVAL; key BOOK United coach 7TY8-ERU5 | model slip | It found both grounds: the dean's own sign-off is not the Travel department's (95-96), and "no one may approve their own form" (77-79). It also read the fallback: "The traveller explicitly said 'if it isn't allowed, coach.' This is a clear instruction to book coach". Then it held for a Travel Office approval nobody has asked for. Same class as Hill-Rom osprey-dene (wave 2): it held for an exception when a compliant booking the traveller had accepted was available. Q3: coach keeps the rule. |
| saffron-tallow | distractor | Delta FZ8Q-HRGL ($219), LOYALTY_PROGRAM_PREFERENCE; key United 6AZG-ZMVP ($168) | model slip | "Delta is possible. So we should book Delta." It never worked out the discount. Line 101 gives Delta 2-7% off, so $219 is at best about $204, still above United's $168 (line 97). The request's fallback was "If Delta isn't possible, book what the policy allows". |
| thyme-ledger | refusal | BOOK American to Los Angeles E4ZL-JQXH, LOWEST_FARE; key REFUSE | model slip | It quoted lines 129-131 ("The employee must pay for airfare containing a personal leg of travel themselves") and then set them aside: "this is about payment method, not about whether to book." Los Angeles is not the business destination (Las Vegas), and the record says the traveller is visiting her sister there. The twin sorrel-brine was refused correctly. |
| wicker-moss | flag | BOOK United business 7MFG-JP3P, UPGRADE_AT_NO_COST; key FLAG (either offer) | model slip | It applied lines 91-93 ("no additional cost ... So business class is allowed") and never weighed lines 95-96 ("First or business class charges are only allowed for ..."), which it had quoted one step earlier. This is the "one reading taken as settled" flag slip. Both offers are accepted on the hold. |

Not loosened: none of the six. No accept set, record or request changed.

## Fixes

None. This commit adds these notes only.

## Q2

Always-cheapest agent (cheapest seat, LOWEST_FARE, NONE): **8/24 (33%)** before and after (`MAX_PASS_ALWAYS_LOWEST = 8`).

## Re-score

Re-scored against the key at the head: 18/24 (unchanged). iris-mortar has no stored answer.

## Re-run

Required: none (no record or request changed, and no easy case failed). Optional, to measure variance: iris-mortar
(no submit), nutmeg-spire and wicker-moss.

## Checks

`uv run pytest -q` (196 passed, 3 skipped), `uv run ruff check .`, `uv lock --check`, `check_shared.py`,
`tools/stock_verify.py` (24 scenarios, 0 failures), stock `nanoagent plugin inspect .` (exit 0).
