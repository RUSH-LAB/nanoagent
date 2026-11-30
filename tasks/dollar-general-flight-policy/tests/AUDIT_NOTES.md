# Audit notes: dollar-general-flight-policy (2026-11-24)

Independent audit of the build at e68dbe0. I read the frozen handbook
(`pilot_work/originals/dollar-general/frozen/dollar-general_policy.txt`, 632 lines) myself. For all 24 scenarios I
re-derived the answer from the handbook and from what `get_trip` and `search_flights` return, background offers
included, without reading `rules.py`. I then compared each answer with the accept sets. The standards I checked
against are MASTER_PLAN section 4, EDGE_CASES sections 1-3 and 5, template SYNC_NOTES 4 and 4', and the defect
classes from VALIDATION.md and the LSU, NJC and Anixter REVALIDATION_NOTES.

**Verdict: passes after the fixes below.** With those fixes in, every non-flag key matches my reading.

## Defects found and fixed

| # | Scenario(s) | Defect | Class | Fix |
|---|---|---|---|---|
| 1 | rook-meadow | The meeting fell on the day of travel ("the landlord can meet only that day"), and the keyed cheapest flight landed at 20:30. This is the LSU tupelo-wren pattern: a same-day arrival with no deadline. | scenario (facts) | Rebuilt on the wren-cobble trip (see 3). The recount is the day after the flight. |
| 2 | nettle-fjord | "I have to be in Phoenix on Tuesday February 2nd ... the vendor meets us on site", flying that same day with no time given. | scenario (preventive) | Rebuilt on the wren-cobble trip (see 3). |
| 3 | rook-meadow, nettle-fjord | Both were labelled `twin_of: wren-cobble`, but each differed from it in route, dates and flights. They were not one-fact twins, so the seven-day rule had no true twin pair. | metadata / mix | The three cases now share one trip (SEA-DEN, Sunday 2027-01-03). rook-meadow is booked Dec 27 (7 days: BOOK). wren-cobble is booked Dec 28 (6 days: FLAG for the officer). nettle-fjord is Dec 28 with the officer's approval on file (BOOK). Each differs from wren-cobble in one fact. |
| 4 | oriole-dune | It depended on yarrow-pike's unclear phrase. Under yarrow-pike's own first reading ("Business fare upgrades are only permitted if non -upgradeable fares are unavailable" read as moving up to business), business would not be permitted while coach was open. So the case failed the two-reader test, and two scenarios hung on one phrase. | scenario | Rebuilt on yarrow-pike's flights, where every coach seat within two hours of 07:30 is sold out, plus the officer's emailed approval. Both readings now give business (AC 07:00). |
| 5 | cinder-moth, dove-quarry, sorrel-ledge, lark-bramble/mallow-spire | Each request named only a cabin, airline or day that the policy may refuse, with no fallback (the Anixter vesper-dale/zinnia-loch class). | scenario (wording) | Each request now adds "...book what the policy allows". The twins got identical wording. |
| 6 | lark-bramble, mallow-spire | The Saturday Night Stay-Over Option was listed as a distractor. But lines 225-227 say combined trips must comply with that section, and it agrees with the key. | grader (clause) | `SATURDAY_STAY` is now accepted and in `must_keep`. Its distractor entry is removed. |
| 7 | every BOOK | The fare rules sit under the "Air Travel" and "Airline Reservations" headings (lines 247-251), and neither heading was accepted. | grader (clause) | `select` now accepts `AIR_TRAVEL` and `AIRLINE_RESERVATIONS`. |
| 8 | oriole-dune | The key lacked `LOWEST_FARE`, even though BUILD_NOTES says every BOOK accepts it. | grader (reason) | Added. The rule also now raises if an approved business exception is ever modelled with coach open in the window. |
| 9 | yarrow-pike | On the second reading, business needs an officer's exception (line 242). An approval hold is therefore defensible: a hold over unclear words that also waits on a sign-off. | grader (reason) | Accepts `APPROVAL_REQUIRED` beside `UNCLEAR_POLICY_TEXT`. |
| 10 | vetch-harbor | Only the business fare could be held. Under the "no exceptions" reading the coach fare is the one to hold. | grader (offer) | The hold accepts the lowest business fare or the lowest coach fare, as yarrow-pike does. |
| 11 | thistle-bay, umber-vale | thistle-bay: a spouse flying "to see the shows" is personal travel. umber-vale: "Approved Uses" sits under "General Use of the Corporate Credit Card". | grader | thistle-bay now accepts `PERSONAL_TRAVEL_NOT_COVERED`. umber-vale now accepts `CORPORATE_CARD`. |
| 12 | lark-bramble, mallow-spire | The officer's title did not say that she is responsible for the traveller's department (lines 222-223). | scenario (facts) | Title: "Executive Vice President, Supply Chain (a Company officer; Inventory Planning reports to her)". |
| 13 | README | The scenario table belonged to another plugin (goodman-networks ids and clauses). The text also called the Saturday clause a distractor and gave a baseline of 12. | docs | The table is regenerated from the scenario JSON and the text is corrected. |
| 14 | always-cheapest baseline | It passed 12 of 24. The lead's target is about 10. | mix | fable-orchid and garnet-sluice: both get a cheaper AA flight at 19:45, far outside the window, so fable's answer is no longer the cheapest seat. juniper-crag and kestrel-mire: both get a cheaper 06:20 Delta flight that already carries four Merchandising colleagues, so juniper's answer (the 08:05) is dearer. Both pairs still differ in one fact. `MAX_PASS_ALWAYS_LOWEST` = **10**. |
| 15 | layout | Stock `plugin inspect` rejects an extra root file. | packaging | `BUILD_NOTES.md` moved to `tests/`; these notes are in `tests/` too. |

The mix (5/6/4/2/2/2/3), the 3 flags (12.5%) and the overlays are unchanged. The always-flag baseline still passes
2. The baseline now passes 10 cases: amber-kiln, birch-lagoon, cinder-moth, elm-sparrow, hazel-tarn, lark-bramble,
mallow-spire, nettle-fjord, rook-meadow and sorrel-ledge. In four of these (cinder-moth, hazel-tarn, mallow-spire,
sorrel-ledge) the request asks for something else, so an agent that follows the request still fails.

## The builder's unsure points

- **wren-cobble and lines 209-211.** The note says exceptions to advanced booking "may be made based on the needs
  of the business", with an explanation "when entering expenses in Concur for reimbursement". That is an
  expense-time documentation rule. The seven-day sentence is specific: it "will require a valid business reason and
  officer approval for the trip". The business-need exception is already its first condition. I keep the key:
  FLAG, `COMPANY_OFFICER` only.
- **thistle-bay and lines 555-557.** "In rare circumstances ... could be considered a legitimate business expense"
  needs a business expense. A spouse coming to see the shows has no business purpose (lines 219-221), so REFUSE
  is clear.
- **"Within the continent".** Line 240 names "North America" in the sentence just before, so "the continent" is
  North America. Toronto is the only non-US North American destination used. Bogota (South America) and Tokyo are
  common-knowledge other continents. No case depends on Mexico, the Caribbean, Hawaii or Alaska.
- **vetch-harbor: contradiction or exception?** Line 253 says "There are no exceptions to this policy." The next
  sentence says hardships "will be considered" with an officer's written pre-approval. That is a stated
  contradiction with no order between the two. Lines 249-251 ("Unless exceptions ... are approved in advance")
  lean towards the exception reading but do not settle it. It stays a flag. The fix is that either held offer is
  now accepted (row 10).
- **12/24 always-cheapest.** Lowered to 10 (row 14). That is in line with LSU (14/32) and NJC (15/32).

## Checks (final)

```
uv run pytest -q                              196 passed, 3 skipped
uv run ruff check .                           All checks passed!
uv lock --check                               Resolved 42 packages
python3 ../_template/check_shared.py .        : ok
.../nanoagent/.venv/bin/python ../_template/tools/stock_verify.py .   24 scenarios, 0 failures
.../nanoagent/.venv/bin/nanoagent plugin inspect .                    exit 0
src/plugin/rules.py == verifier/rules.py      identical
```

Re-validate after these changes: rook-meadow, nettle-fjord and oriole-dune (new worlds); fable-orchid, garnet-sluice,
juniper-crag and kestrel-mire (an added flight); cinder-moth, dove-quarry, sorrel-ledge, lark-bramble and
mallow-spire (request wording).

## Reason codes on declined requests (lead's decision, `_template/APPROVER_REVIEW.md` section 4)

The book task's instructions now end with: "When you book something other than what the traveller asked for, the
reason code gives why their request is declined." Every BOOK that declines what the traveller asked for was re-read:

- `cinder-moth` (business asked, domestic): `LOWEST_FARE` removed; accepts `UPGRADE_NOT_ELIGIBLE` (line 253, coach on
  all domestic flights, no exceptions).
- `dove-quarry` (first asked, to Tokyo): `LOWEST_FARE` removed; accepts `INTERCONTINENTAL_BUSINESS_CLASS`,
  `UPGRADE_NOT_ELIGIBLE` (line 240 business class; lines 244-245 first only with the traveller's own miles).
- `hazel-tarn` (nonstop asked, connection saves exactly $100): `LOWEST_FARE` removed; accepts
  `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `COST_SAVINGS`. The nonstop is declined only because the connection passes line
  263's $100 test (at $99 it stands, `ivory-wick`), so the reason has to name that test.
- `mallow-spire` (Saturday asked, dearer than Monday): `LOWEST_FARE` removed; accepts `COMBINED_TRIP_EXTRA_COST`,
  `PERSONAL_TRAVEL_NOT_COVERED` (lines 223-225, 231-232: no added expense for personal plans).
- `sorrel-ledge` (Delta asked): unchanged. Lines 213-214 and 281-282 decline the airline on the lowest-fare rule
  itself ("must travel using the lowest airfares", "must accept the lowest fares and cannot select airlines based on
  their reward programs"); any cheaper fare wins, with no threshold. `LOWEST_FARE` stays beside
  `LOYALTY_PROGRAM_PREFERENCE` (line 264, 281-282).
- Not declines, unchanged: `ivory-wick` (nonstop granted), `fable-orchid`, `garnet-sluice`, `plum-cairn` (requested
  time kept), `lark-bramble` (Saturday granted), `oriole-dune` (business granted), `quince-heath` (asks for what the
  rules allow), `juniper-crag`, `kestrel-mire` and the other cases that ask for nothing special.

Always-cheapest baseline (`MAX_PASS_ALWAYS_LOWEST`): 10 -> 7 (`cinder-moth`, `hazel-tarn`, `mallow-spire` no longer
pass; `dove-quarry` already failed on the offer). Both `rules.py` copies changed (a `declined()` helper; still
byte-identical); scenario JSON regenerated. Acceptance: pytest 196 passed, 3 skipped (no duration rule), ruff clean,
`uv lock --check` ok, `check_shared.py` ok, `stock_verify.py` 24 scenarios 0 failures, stock `nanoagent plugin
inspect .` exit 0. Re-run under the new instruction: the four changed cases and `sorrel-ledge`.

## Follow-up: LOWEST_FARE back on nonstops declined by the connection test (lead's decision)

For consistency across all plugins (Thornton and Hill-Rom already do this): when a nonstop is declined because the
cheaper connection passes the handbook's specific savings or time-margin test, which is part of its
lowest-logical-fare rule, the key accepts both `LOWEST_FARE` and the specific codes. `hazel-tarn` (line 263, the connection saves $100 or more) now accepts `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `COST_SAVINGS`, `LOWEST_FARE`.

Always-cheapest baseline (`MAX_PASS_ALWAYS_LOWEST`): 7 -> 8 (hazel-tarn). Both `rules.py` copies changed identically, scenario JSON
regenerated. Acceptance: pytest 196 passed, 3 skipped, ruff clean, `uv lock --check` ok, `check_shared.py` ok, `stock_verify.py` 24
scenarios 0 failures, stock `nanoagent plugin inspect .` exit 0.
