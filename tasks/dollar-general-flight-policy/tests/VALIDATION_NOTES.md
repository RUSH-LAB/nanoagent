# Validation notes: dollar-general-flight-policy (paid wave 2 validation, 2026-11-25)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_w2_2026-11-25/` (arm `full`, DeepSeek V4 Flash,
temperature 0, max_steps 6), plugin head cce3252. Line numbers are lines of `src/plugin/data/policy.txt`.
Standard: `pilot/ladder/runs/validation_2026-11-24/VALIDATION.md` and `_template/APPROVER_REVIEW.md` (Q1 fair,
Q2 needs the handbook, Q3 within the rules).

## Results

| | |
|---|---|
| valid | 19/24 = 79.2% |
| easy valid | 5/5 |
| by category | boundary 5/6, distractor 2/2, easy 5/5, flag 1/3, hidden 2/2, multi 3/4, refusal 1/2 |
| always-cheapest agent | 8/24 (33%), unchanged |

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| kestrel-mire | boundary_twin | BOOK 06:20 Delta (cheapest), LOWEST_FARE; key 09:30 American | model slip | It counted right: "If Lauren also takes DL 1857, that would be 5 employees from the same department ... exceeding the limit of 4", and the same for DL 580. Then: "Given Karen approved the group travel, booking DL 1857 is fine." Lines 296-297 say "must not exceed ... four employees from the same department"; lines 297-299 make the trip approver review team arrangements, they grant no exception. The twin juniper-crag has the same record, request and sign-offs and was answered right (the 08:05), so the sign-off does not mislead by itself; here the model rationalised once both Delta flights were blocked. |
| oriole-dune | multi_rule | clause CLASS_OF_SERVICE; key International Travel / lowest-fare / authorization sections (everything else right) | model slip | It placed Toronto "within the continent" under lines 240-241, then justified business by the domestic section: "Standard class of service on all domestic flights is coach class. There are no exceptions ... Hardship situations will be considered" (lines 253-255), reading the officer's business-class approval as a hardship approval. The exception this case rests on is lines 241-242 (International Travel); line 253 covers domestic flights only and says the opposite. The clause is the field that separates the two sections. |
| umber-vale | refusal | clause SPOUSE_AND_PERSONAL; key card-use / scope sections (decision and reason right) | model slip | "This is combined business/personal? No, it's purely personal ... But this is purely personal." It then picked the spouse/combined-travel section anyway. Lines 218-224 cover people accompanying an employee on business and combining business with personal travel; neither is the ground. The ground is lines 86-88 and 92-94 (card for business only, no personal charges) and 32-35 (company business). Not widened. The same clause pick appears in standex quince-ember and goodman-networks thistle-bay (a model tendency to map PERSONAL_TRAVEL_NOT_COVERED to a heading with "personal" in it). |
| vetch-harbor | flag | BOOK morning business, CLASS_EXCEPTION_APPROVED, COMPANY_OFFICER; key FLAG, UNCLEAR_POLICY_TEXT | model slip (borderline) | It quoted line 253 ("There are no exceptions to this policy") and moved straight to the hardship sentence: "Denise ... has approved the hardship in writing ... So we can book business class." It never weighed the "no exceptions" reading. The audit (AUDIT_NOTES, open question) judged the contradiction real: the two sentences carry no order, and lines 249-251 lean to the exception reading without settling it. Risk for the lead: the BOOK reading is the stronger one ("considered, but must be pre-approved" reads as the exception mechanism), so if a re-run books business again, consider making this a hold over a missing pre-approval instead. Not changed now: the hold accepts both offers and the model did not see the question. |
| yarrow-pike | flag | REFUSE, NO_COMPLIANT_OFFER; key FLAG business 07:00 or coach 12:30 | model slip | It never weighed lines 242-244 ("Business fare upgrades are only permitted if non -upgradeable fares are unavailable on any flights within a two hour travel window"). It treated the two-hour guideline (lines 261-262), which is a lowest-fare consideration, as a ban on the 12:30 coach seat, and refused although it had found a coach seat: "I think the cleanest interpretation: There is no economy offer available at the requested time ... So there is no compliant offer." A refusal is right on neither reading. |

No scenario or grader defect. No budget or cap failure (all runs submitted).

## Fixes

None. No accept set was widened. Keys, worlds and rules are unchanged (always-cheapest 8/24).

## Re-run

Nothing is required. Optional watch: vetch-harbor (see the risk above).

## Follow-up from the cross-plugin review (second commit)

**Latent grader gap, hazel-tarn (required connection, nonstop declined):** in the same wave the model booked the
right connection with `ALTERNATE_ROUTE_WITHIN_MARGIN` (FedEx juniper-slate: "the alternate (connecting) route is
within the acceptable margin") and with `ALTERNATE_ROUTE_TOO_EXPENSIVE` (Carter's jade-pennant). The shared codes
carry no descriptions, so both read as the line 263 test. hazel-tarn accepted only the second; it now accepts both
(both `rules.py` copies, `tests/build_scenarios.py`, README, regenerated JSON). The twin ivory-wick is still told
apart by the offer. hazel-tarn passed in this run, so no re-run is needed. The always-cheapest agent answers
`LOWEST_FARE`, already accepted: still 8/24. All six checks pass (pytest 196 passed, 3 skipped).
