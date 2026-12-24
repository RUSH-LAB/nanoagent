# Build notes: dollar-general-flight-policy (wave 2, 2026-11-24)

Built to `pilot_work/tier_plan/build/WAVE2_BUILD_BRIEF.md` from the frozen handbook
`pilot_work/originals/dollar-general/frozen/dollar-general_policy.txt` (6,528 words, 632 lines, sha256 `8d62891b...6fdd7`;
raw PDF sha256 `c995e624...dd7`). Under 10,000 words, so 24 scenarios (EDGE_CASES 5.1). Made with
`_template/instantiate.py` (`--slug dollar-general --task-id book-dollar-general-flight --background 0 --scenarios 24`);
`tests/build_scenarios.py` writes the scenario JSON.

## Decisions taken without asking (recommended choice each time)

1. **No duration rule.** The policy's cabins turn on destination only (domestic coach, line 253; coach within the
   continent, business class from North America to other continents, lines 240-241). `DURATION_RULES = ()`,
   `rules.over` raises, `DURATION_CASES = []` (the parametrized duration tests are skipped as empty).
2. **Categories the policy does not support, left out:** refundable fares, overnight stops, round trips (the
   Saturday-night clause prices a round trip; it is only a distractor), duration-based cabins. The 50-mile airport
   guideline (line 265, "should be considered") is soft and untested.
3. **Rules coded:** trip pre-approval by workplace (lines 181-185); under 14 days needs a reason, under 7 also officer
   approval (198-201, strict "less than seven"); lowest fare within two hours of a requested departure or arrival
   (257-262, inclusive, tested at 115/125 minutes, never at the edge); a connection taken when it saves 10,000 cents
   or more (263, inclusive, tested at 10,000/9,900); no preferred carrier or reward-programme choice (264, 281-282);
   domestic coach with no exceptions (253); within-continent coach with officer-approved exceptions (240-242);
   intercontinental business, first only on own miles (240, 244-245); four employees per department / three officers
   per flight (296-297); combined personal travel with officer approval and no extra cost (222-233); spouse travel
   without business purpose refused (219-221, 554-555); personal trips on the card refused (86-88, 92-94).
4. **Approvers:** every BOOK relies on the trip pre-approval on file. Built first to SYNC_NOTES 4(a) (role only), then
   switched to the lead's 4' amendment the same night: BOOK/REFUSE accept the on-file role(s) **and** `NONE`
   (`rules.answer` adds `NONE` to every non-hold); a hold accepts only the awaited role (`wren-cobble`:
   `COMPANY_OFFICER`) or, for unclear words, `NOT_NAMED`/`COMPANY_OFFICER`/`TRAVEL_ADMINISTRATOR`.
   `MAX_PASS_ALWAYS_LOWEST` = 12 (it was 0 under 4(a)); `MAX_PASS_ALWAYS_FLAG` = 2.
5. **Flags (3 of 24, 12.5%):** `vetch-harbor` ("There are no exceptions to this policy." against the hardship
   sentence), `yarrow-pike` ("Business fare upgrades are only permitted if non -upgradeable fares are unavailable"; the
   stray space is the frozen text's; both the business fare in the window and the later coach fare are accepted
   holds), `wren-cobble` (approval required: 6 days, no officer).
6. **"Within the continent"** taken as North America = US, CA, MX (common geography; Toronto is the only non-US
   continental destination used). HNL, ANC, SJU, GUM and Turkey are deliberately unmodelled (rules raise).
7. **Origin airports:** the company's Store Support Center is in Goodlettsville, TN (Nashville, BNA), which the shared
   world lacks; trips start from listed airports and records do not claim the traveller is at the SSC building.
8. **Decoy reason codes:** NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT,
   CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED,
   PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER. Dropped after grepping the text:
   the two WEEKEND_* codes (line 230 speaks of a weekend stay when combining trips), EXTENDED_TRAVEL_SAVINGS (the
   Saturday stay-over's "net savings"), TRAVEL_PACKAGE_NOT_ITEMIZED.
9. **Validation lessons applied** (VALIDATION.md): `LOWEST_FARE` accepted on every BOOK beside the specific code;
   no trip record carries a return date; background offers 0 where a background flight could fall inside the time
   window (`plum-cairn`, `yarrow-pike`); a second pinned search only where the record names a second day to leave,
   and the task instructions say to search it.

## Checks (outputs)

```
$ uv run pytest -q
196 passed, 3 skipped in 2.49s            (the 3 skips: empty DURATION_RULES / DURATION_CASES parameter sets)
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages in 19ms
$ python3 ../_template/check_shared.py .
: ok
$ nanoagent plugin inspect .              (stock checkout, read-only)
exit 0
$ nanoagent plugin pack . <scratch>/dollar-general-flight-policy.tar.gz
packed . into .../dollar-general-flight-policy.tar.gz (170114 bytes)
$ python ../_template/tools/stock_verify.py .
24 scenarios, 0 failures                  (each: right=True score=1.00 identical=True wrong-decision-rejected=True)
```

## Independent blind read (non-flag scenarios)

Re-derived from the handbook text and the tool outputs (trip record and pinned offers as `search_flights` lists
them), not from `rules.py`. All 21 agree with the key.

| Scenario | Derivation | Agrees |
|---|---|---|
| amber-kiln | domestic coach (253); lowest seated fare UA 09:40 19,600 (17:05 18,900 sold out) | yes |
| birch-lagoon | DL via ATL 19,900 saves 11,500 on the 31,400 nonstop (263): lowest | yes |
| cinder-moth | business asked, domestic, no hardship: coach (253); lowest AS 35,600 | yes |
| dove-quarry | ORD-HND to another continent: business (240); first only on own miles (244-245); NH 486,000 | yes |
| elm-sparrow | ORD-YYZ within the continent: coach (241); UA 26,100 | yes |
| fable-orchid | asked 08:00; 09:55 is 115 min after, in window (261); 24,900 lowest | yes |
| garnet-sluice | 10:05 is 125 min after, outside; 15:30 outside; only 07:10 (30,400) in window | yes |
| hazel-tarn | connection 31,800 saves exactly 10,000 on 41,800 nonstop: "$100 or more" (263) | yes |
| ivory-wick | saves 9,900: need not be considered; nonstop asked for, 41,800 | yes |
| juniper-crag | DL 580: 3 Merchandising + 1 Real Estate, traveller makes 4 of the department (296-297): book 22,400 | yes |
| kestrel-mire | DL 580: 4 Merchandising, traveller 5th: next lowest AA 24,100 | yes |
| lark-bramble | officer approved combining (222-223); Saturday 27,900 < Monday 32,400: no extra cost, book Saturday | yes |
| mallow-spire | Saturday 36,900 > 32,400: arrangements not changed (223-225), book Monday DL | yes |
| nettle-fjord | Jan 27 to Feb 2 = 6 days < 7: reason and officer approval on file (200-201); WN 34,200 | yes |
| oriole-dune | LGA-YYZ within continent; officer exception approved in advance, e-mailed to TA (241-242): AC business 68,900 | yes |
| plum-cairn | land ~15:00, window 13:00-17:00 arrivals: DL via ATL (13:45) 19,800 and UA 12:10 (14:15) 31,200; saving 11,400 (263) | yes |
| quince-heath | Bogota is South America: business (240); AA via MIA 162,000 saves 16,000 on cheapest nonstop business 178,000 | yes |
| rook-meadow | Feb 24 to Mar 3 = 7 days, not less than 7: reason enough; B6 17:50 25,800 | yes |
| sorrel-ledge | no preferred carrier (264), not by rewards (281-282): AA 22,400 over Delta | yes |
| thistle-bay | spouse for the shows, no bona fide business purpose (219-221): refuse | yes |
| umber-vale | personal trip on the corporate card (86-88, 92-94): refuse | yes |

Judgment calls a second reader might question (recorded, not changed): `wren-cobble` rests on reading the note at
lines 209-211 ("Exceptions to the advanced booking ... may be made based on the needs of the business") as an
expense-time explanation that does not waive the officer approval the seven-day sentence requires "for the trip";
`thistle-bay` treats lines 555-557 (spouse expense "in rare circumstances ... travel administrator approval") as not
reaching a trip with no business purpose; the window rule is read as restricting the comparison set to flights
within two hours of the requested time.

## Hosted cap

Policy 43,527 characters: about 10,500 input tokens on the first `full` call (0.2 a character + 1,800). Trip record
250-500 tokens, a search 800-2,300. 3-call runs about 34,000-37,000 input tokens; the two 4-call cases about 51,000
before the final message. All under 65,536; a repeated search on a 4-call case would come near the cap.

## Template change requests

- Add BNA (Nashville) to the shared `world.py` airports (AA/WN/DL could reach it through hubs), so Dollar General
  trips can start at the company's home airport. Worked around: other origins.
- The skeleton's `README.md`, `product/product.yaml` and `tests/plugin_spec.py` keep Thornton text that instantiate.py
  does not rewrite; harmless, but a placeholder skeleton would avoid stale text.
- SYNC_NOTES 4' could say explicitly how a BOOK relying on two on-file sign-offs (trip + officer) is scored; here both
  roles and `NONE` are accepted.
