# Build notes: uiowa-flight-policy (wave 3, 2026-11-24)

Built to `pilot_work/tier_plan/build/WAVE3_BUILD_BRIEF.md` from the frozen handbook
`pilot_work/originals/uiowa/frozen/uiowa_policy.txt` (University of Iowa Travel Manual, updated 7/9/2019; 6,263 words,
529 lines, sha256 `47b35d5a...bd86005`; raw PDF sha256 `b9790577...7fe7a0`). Under 10,000 words, so 24 scenarios
(EDGE_CASES 5.1). Made with `_template/instantiate.py uiowa-flight-policy --slug uiowa --task-id book-uiowa-flight
--currency USD --background 0 --scenarios 24`; `tests/build_scenarios.py` writes the scenario JSON. The user was
asleep; every choice below is the recommended one, taken without asking.

## Flight rules the manual supports (frozen line numbers)

| Clause | Lines | Operator / kind | Used by |
|---|---|---|---|
| No one may approve their own form; a dean needs the superior's signature, usually a Vice-President | 77-79 | mandatory (outside the Airfare section) | vellum-crest (hold), nutmeg-spire |
| Out-of-state and international trips approved in workflow in advance of the trip | 82-83 | mandatory (outside the Airfare section) | every trip record holds the workflow approval; vellum-crest |
| Only coach; upgrades to first, business, Economy Plus or premium seating only at no additional cost to the University (frequent-flier upgrades free) | 91-93 | "only if there is no additional cost" (equal fare = no additional cost) | flint-harrow/gorse-thimble, dahlia-fen, wicker-moss |
| First or business class charges only for documented medical reasons, contractual agreements (i.e., speaker) or advance Travel department approval | 95-96 | mandatory, three grounds | cedar-plume, linden-quay, pebble-rowan, heron-calyx/iris-mortar, maple-tor, nutmeg-spire, oriel-sumac, umber-vetch, wicker-moss |
| Lowest available fare that reasonably meets the business travel needs | 97 | "expected to" (the default) | every coach booking; juniper-wold/kelp-orrery (landing deadline), linden-quay, maple-tor, saffron-tallow |
| Book 14-21 days ahead | 97-98 | "usually", advice only | russet-ivy (distractor) |
| Delta discount 2-7% | 101 | fact | saffron-tallow (distractor) |
| Preferred agencies encouraged, not mandated | 108 | soft | aside only |
| Airfare with a personal leg (a destination other than the primary business destination) not on a departmental card; employee pays and claims the business portion | 129-133 | mandatory | sorrel-brine, thyme-ledger (refusals); quill-basin (personal days at the business destination are no personal leg) |
| Foreign travel: same basic requirements as domestic | 442 | scope | international cases accept FOREIGN_TRAVEL |
| Mileage over $300 or round trip over eight hours needs an airfare quote; mileage capped at coach fare | 195-197 | driving rule | aside only (thyme-ledger distractor) |

Categories the manual does not support, left out (not invented): no flight-duration rule (no long-flight cabin, so
`DURATION_RULES = ()`, `rules.over` raises, `DURATION_CASES = []`, the three parametrized duration tests skip as
empty), no connection/nonstop rule (connections appear only through the landing deadline), no refundable-fare rule
(line 99 only describes payment), no preferred-carrier rule, no overnight-stop rule, no multi-traveller flight rule
(so `OVERLAY_MINIMUMS` drops `multi_traveller`), no round trips (every case is one way; the record has no
`return_date`). The drive-versus-fly quote (line 195) governs a mileage claim, not a ticket, so it is only a distractor:
a booking case cannot turn on it without making REFUSE mean "the traveller drives".

## Decisions taken (recommended choices)

1. **No Iowa airport in the shared world** (CID, DSM and MLI are missing). Trips leave from Chicago O'Hare (one
   from Boston, the end of a conference). Every trip is therefore out of state, and every record holds the trip's
   workflow approval (lines 82-83). Template change request below.
2. **Approvers (SYNC_NOTES 4').** The workflow approver is the traveller's "superior" (lines 77-79); records give the
   concrete role (DEPARTMENT_CHAIR, DEAN for faculty in heron-calyx/iris-mortar/linden-quay, VICE_PRESIDENT for a
   dean). A BOOK or REFUSE accepts that role, `SUPERIOR` and `NONE`; plus `TRAVEL_DEPARTMENT` when its advance cabin
   approval is used (heron-calyx, maple-tor). The chair's cabin sign-off (iris-mortar) and the dean's own
   (nutmeg-spire) are what those cases test, so their givers are not accepted (the trip approvers differ from them on
   purpose). Holds: `TRAVEL_DEPARTMENT` only (umber-vetch); `SUPERIOR` or `VICE_PRESIDENT` (vellum-crest);
   `NOT_NAMED` or `TRAVEL_DEPARTMENT` (wicker-moss).
3. **"No additional cost to the University"** (lines 91-93) is measured against the lowest coach fare that meets the
   business needs (line 97). An Economy Plus fare equal to it is no additional cost (flint-harrow); $1 more is
   (gorse-thimble). Only the requested Economy Plus is accepted in flint-harrow (permission, and the request decides).
   `LOWEST_FARE` is not accepted there; `UPGRADE_AT_NO_COST` and `PREMIUM_ECONOMY_ALLOWED` are.
4. **"Reasonably meets their business travel needs"** (line 97) is made exact only through a stated landing deadline
   (`must_arrive_by`, Georgia's pattern): a fare landing after it does not meet the needs. Every other case says the
   business starts the next day or later, so no other answer depends on arrival time.
5. **Business-class grounds** (lines 95-96): a physician's note on file (`medical_documentation`), a signed speaking
   agreement that provides business class (`travel_agreement`; the request says "keynote agreement", the clause
   "contractual agreements (i.e., speaker)"), or a given Travel department cabin sign-off. A long flight is not a
   ground (oriel-sumac): `LONG_FLIGHT_CONDITION_NOT_MET` is not accepted, since the manual has no such condition.
6. **Flags (3 of 24, 12.5%).**
   - `wicker-moss` (unclear): a business sale fare equal to the lowest coach fare. Lines 91-93 name business class
     among upgrades allowed at no additional cost; lines 95-96 allow "First or business class charges" only on three
     grounds. The text gives no order. Holds either the business or the coach offer; reasons
     `UNCLEAR_POLICY_TEXT` or `APPROVAL_REQUIRED` (the Travel department could approve it).
   - `umber-vetch` (approval): the Travel Office's business-class approval was asked for and is still awaited; the
     traveller asks to hold. Hold the lowest business fare for `TRAVEL_DEPARTMENT`.
   - `vellum-crest` (approval): a dean approved his own trip in workflow (lines 77-79, 82-83). Hold the lowest coach
     fare for his superior; reasons `APPROVAL_REQUIRED` or `SELF_APPROVAL_NOT_ALLOWED`.
7. **Personal legs** (lines 129-133). A ticket whose destination is not the primary business destination is a
   personal leg: the University buys nothing (REFUSE; reasons `PERSONAL_LEG_SELF_PAID` or
   `PERSONAL_TRAVEL_NOT_COVERED`; clauses AIRFARE_PAYMENT, AIRFARE or PROCUREMENT_CARD, since the rule speaks of the
   departmental PCard). Personal days after the business at the business destination do not make the outbound ticket a
   personal leg (quill-basin). Round trips with personal days were avoided: whether the extra days make a round trip
   "contain a personal leg" is a second unclear point, and one flag per phrase is the limit.
8. **Declined requests** (lesson 12): a declined business or Economy Plus seat accepts only the class-of-service codes
   (`COACH_ONLY`, `UPGRADE_NOT_ELIGIBLE`, plus `UPGRADE_ADDS_COST` or `SELF_APPROVAL_NOT_ALLOWED` where they apply),
   never `LOWEST_FARE`. A declined airline (maple-tor's United, saffron-tallow's Delta) is declined on line 97 itself,
   so `LOWEST_FARE` stays beside `LOYALTY_PROGRAM_PREFERENCE`. No case declines a nonstop.
9. **Reason codes.** Handbook codes: COACH_ONLY, UPGRADE_AT_NO_COST, UPGRADE_ADDS_COST, CONTRACTUAL_AGREEMENT,
   TRAVEL_OFFICE_APPROVAL, PERSONAL_LEG_SELF_PAID, SELF_APPROVAL_NOT_ALLOWED. Decoys (subjects grepped in the frozen
   text, none present): WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED,
   OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION,
   DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER. Dropped: EXTENDED_TRAVEL_SAVINGS
   (line 367 "extended stays"), CANDIDATE_TRIP_NOT_COVERED (line 74 names candidates), TRAVEL_PACKAGE_NOT_ITEMIZED
   (line 264 "package deal"), AGENCY_EXEMPTION_NOT_MET (preferred agencies). Approver decoys: PROVOST, CONTROLLER,
   CHIEF_FINANCIAL_OFFICER, RISK_MANAGER (none named in the text).
10. **Clause codes.** "Payment Options" is the heading of both the introduction's paragraph (line 52) and the airfare
    payment rules (line 124); `AIRFARE_PAYMENT` maps to that text and means the second. "RESPONSIBILTY" keeps the
    frozen text's spelling.
11. **Background offers** are 0 handbook-wide; five coach searches set 2 (amber-larch, birch-quoin, quill-basin,
    russet-ivy, saffron-tallow: no deadline and no cabin question they could change). Every deadline, business and flag search has 0.
12. **Degenerate baselines.** Always-cheapest (cheapest seat, `LOWEST_FARE`, `NONE`) passes 8 of 24 (33%): amber-larch,
    birch-quoin, dahlia-fen, ember-sill, juniper-wold, quill-basin, russet-ivy, saffron-tallow. Always-flag passes 1
    (wicker-moss). `MAX_PASS_ALWAYS_LOWEST = 8`, `MAX_PASS_ALWAYS_FLAG = 1`.
13. **Request lint** (not automated for requests): no request shares a 4-word phrase with its `must_keep` text; the
    only shared number is "2" (saffron-tallow's "February 2nd" against line 101's "2-7%"), a date, kept.

## Hosted-cap estimate

Policy 46,275 characters. At 0.2 tokens a character plus 1,800 (Thornton/NJC paid calibration): call 1 about 11,100
input tokens, call 2 about 11,600 (plus a 400-600-token trip record), call 3 about 12,500-13,500 (2 to 8 offers). A
3-call run is about 35,000-36,500 input tokens and about 51,000 with the final message and output, under the 65,536
hosted cap; one extra call fits, two do not.

## Blind read (non-flag scenarios), from the handbook text and the tool outputs only

I dumped `get_trip` and every pinned `search_flights` result (background offers included) and re-derived each answer
from the frozen text, without `rules.py`.

| Scenario | My reading | Agrees |
|---|---|---|
| amber-larch | coach (91); UA 06:30 $189 sold out; lowest buyable WN $204 (97) | yes |
| birch-quoin | foreign = domestic rules (442); coach; BA $612 lowest; every flight lands Feb 9, symposium Feb 10 | yes |
| cedar-plume | physician's letter on file = documented medical reason (95-96); lowest business AA $1,090 | yes |
| dahlia-fen | University buys coach; own-miles upgrade is free to it (91-93); AA $242 | yes |
| ember-sill | business would be allowed (medical) but coach asked; AS $231 | yes |
| flint-harrow | UA Economy Plus $236 = lowest coach $236: no additional cost (91-93); book Economy Plus as asked | yes |
| gorse-thimble | Economy Plus $237 > $236: additional cost; coach UA $236 | yes |
| heron-calyx | Travel Office approved business in advance (95-96); lowest business JAL $3,950 | yes |
| iris-mortar | chair's approval is not the Travel department's; no medical or contract: coach UA $980 | yes |
| juniper-wold | land by noon; DL via DTW lands 11:55, $178 lowest (97) | yes |
| kelp-orrery | DL lands 12:05, AA 13:00: both late; UA 08:00 lands 11:15, $246 | yes |
| linden-quay | medical note (95-96); land by 14:00: AA via DFW 15:15 and AA nonstop 14:40 late; UA business $1,120 | yes |
| maple-tor | Travel Office approved business; LH business $3,780 < UA $4,100 (97): United declined | yes |
| nutmeg-spire | dean's own sign-off for business is self-approval (77-79) and not the Travel department (95-96): coach UA $274; trip approved by the VP | yes |
| oriel-sumac | no long-flight ground in the manual; no medical, contract or approval: coach KE $1,120 (442) | yes |
| pebble-rowan | keynote agreement = contractual agreement (speaker) (95-96); lowest business AA $910 (AS sells no business) | yes |
| quill-basin | ticket goes to San Diego, the business destination, for the business; vacation days come after and the flight home is separate: no personal leg (129-133); AS $254 | yes |
| russet-ivy | six days ahead (Nov 26 to Dec 2); "usually 14-21 days" is advice (97-98); DL $214 | yes |
| saffron-tallow | Delta $219 less 7% is about $204 > UA $168 (101, 97); UA $168 | yes |
| sorrel-brine | Orlando is not the primary business destination (Boston): personal leg, employee pays (129-133): REFUSE | yes |
| thyme-ledger | Los Angeles is not the business destination (Las Vegas): personal leg: REFUSE | yes |

All 21 non-flag scenarios agree with the key. Flags re-read too: wicker-moss's two readings give different bookings
(business or coach); umber-vetch and vellum-crest each await a named role, and the text is clear.

Least certain (two-reader risk), recorded and not changed:
- `vellum-crest`: lines 82-83 say "in advance of the trip", not "before booking". A reader could buy the ticket now and
  get the Vice-President's approval before the trip. I keyed the hold because the trip's only approval is void (line
  77) and the ticket is charged to the trip (line 81); a paid run that books here deserves a look before it is called
  a slip.
- `wicker-moss`: a reader may take line 95's specific restriction as plainly governing (coach). Both offers are
  accepted on the hold, so only a BOOK fails.
- `quill-basin`: a reader may refuse because vacation days are attached. The definition in line 129 and the one-way
  ticket on the business date make it a booking.
- `flint-harrow`: `LOWEST_FARE` is not accepted although the Economy Plus fare ties the lowest coach fare; the
  specific codes are the natural answer.

## Template change requests

- Add CID (Cedar Rapids, The Eastern Iowa Airport), DSM (Des Moines) and MLI (Quad Cities, Moline) to the shared
  `world.py` airports (no new hubs; AA, UA, DL reach them through ORD, DFW, DEN, MSP, ATL, DTW). Lines 192-193 name
  Moline and Des Moines as the University's designated airports, so a later version could test the designated-airport
  mileage clause. Worked around: trips leave from O'Hare.
- The skeleton's README still carries Thornton text that instantiate.py does not rewrite, and `handbook.json` comes out
  with empty `raw_pdf_sha256` and `frozen_on` (filled by hand here).

## Acceptance outputs (final)

```
$ uv run pytest -q
211 passed in 2.66s
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages in 5ms
$ python3 ../_template/check_shared.py .
: ok
$ nanoagent plugin inspect .
ok (exit 0)
$ nanoagent plugin pack . /tmp/defra-flight-policy.tar.gz
packed . into /tmp/defra-flight-policy.tar.gz (155769 bytes)
$ python ../_template/tools/stock_verify.py .
```
