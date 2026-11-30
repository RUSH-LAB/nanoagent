# Build notes: alaska-aam60-flight-policy

Wave 3 build of 2026-11-24 (overnight), following `pilot_work/tier_plan/build/WAVE3_BUILD_BRIEF.md`. No paid calls,
no network, no pushes. Decisions were taken without asking, as the brief says; each is recorded here.

## Handbook

- Frozen text: `pilot_work/originals/alaska-aam60/frozen/alaska-aam60_policy.txt`, 10,574 words, 1,190 lines, sha256
  `fc061bd4...d4a5` (raw PDF `da8b2d8c...673c`). Over 10,000 words, so 32 scenarios (EDGE_CASES 5.1).
- Clean extraction; the two-column section index at the top wraps two titles, which no scenario cites.
- Task id `book-alaska-flight` (passed as `--task-id`: the slug's digits "60" occur in clause text, e.g. "AAM 60.080").
- Background offers are off (`background_offers: 0`, and every pinned search has `"background": 0`).
- Currency USD (fares in cents).

## Which clause decides

| Topic | Clause that decides | Notes |
|---|---|---|
| Default fare | 60.050, lines 328-330 (statute: "the lowest ticket class fare for the most direct route"), 341-342 (best fare that meets the business needs); 60.020 Ticket Class, lines 129-130 ("to accomplish the business purpose") | A flight landing after the business starts does not accomplish it (`must_arrive_by`) |
| Higher cabin | 331-336 (three exemptions), 338-340 (first or business only as a complimentary upgrade) | Premium economy is not the lowest class |
| Economy sold out | 331-333 (lowest class not available; waiting would delay) | `kittiwake-bay` |
| DOA authorization | 334-336 | `glacier-wren` |
| Refundable | 345-346 (the agency's business decision) | Only the "refundable needed" side is a case |
| Fly America / Open Skies | 347-358 | `raven-sound`, `heather-strand` |
| Contractors | 377-378 (no state contract airfares), 341-344 | `sedge-moraine` |
| E-certificates | 379-385 | `alder-eyrie` |
| Excess cost, luxury | 386-389 | `dipper-bluff` |
| Approvals | 273-275 (in advance; the travel plan), 284-286 (re-approval over 20%), 287-296 (agency, commissioner or designee, Governor's Office outside Alaska) | |
| Day before / extra night | 60.040 General Travel Approval Policies, lines 309-315 | Supervisors may approve exceptions (314-315) |
| Trip home on days off | 316-321 | |
| Personal deviation | 60.080, lines 496-500, 503-506, 529-535 | |
| Companions | 60.220, lines 976-977; 302-303 | |
| Larger travellers, wheelchairs | 60.190, lines 853-857, 864-870 | |

## Categories the handbook supports, and what it lacks

- No flight-length threshold at all: `DURATION_RULES = ()` and `DURATION_CASES = []`; `rules.over` raises for any
  name (the three duration tests skip, as for Georgia).
- No connection or overnight-stop rule, so the multi-leg overlay has no overnight case (EDGE_CASES 5.3 asks for one
  only "where the handbook has a rule on it"). Multi-leg cases: `tundra-bell`, `glacier-wren`, `raven-sound`.
- Multi-traveller: only the companion rule (976-977): `tern-hollow`.
- In-state travel (approval by the agency and commissioner only, lines 288-289) has no case: the shared world has
  no Alaska airport but ANC (see template change requests).
- Not modelled, on purpose: the escort exception (338-340; it changes no booking, since a complimentary upgrade is
  the airline's, after purchase), the two-coach-seats branch of 853-855 (one ticket per case: only the side where
  first class costs less), the date-extension exception of 535-538 ("agencies may opt": discretionary),
  cost-sharing agreements (322-326), third-party payment (60.230), privately owned aircraft and charters.
- Avoided: a cheaper connection against a dearer nonstop. Whether "the lowest ticket class fare for the most direct
  route" (328-330) caps price at the nonstop's fare or requires the nonstop, read with "circuitous routes" (386),
  splits readers; with two unclear-text flags already used, no case puts a cheaper connection next to a nonstop.

## Decisions taken without asking

1. **Anchorage only.** ANC is the only Alaska airport in the shared world (JNU and FAI are missing). Every case is
   an Anchorage-duty-station trip to or from outside Alaska. Template change request 1.
2. **Approvers (SYNC_NOTES 4').** Every out-of-state BOOK has the three trip approvals on file and accepts AGENCY,
   COMMISSIONER_OR_DESIGNEE, GOVERNORS_OFFICE and NONE, plus the role of any extra sign-off it relies on
   (SUPERVISOR in `fireweed-cove`, DEPARTMENT_OF_ADMINISTRATION in `glacier-wren`, DIVISION_DIRECTOR in
   `caribou-fell`). Holds accept only the awaited roles (`sorrel-inlet`: GOVERNORS_OFFICE; `seal-lantern`: the three
   chain roles and NOT_NAMED, since 284-286 says "re-approved" without naming who). The division director's
   trip-home sign-off on `lynx-fell` and `vole-ridge` is one he had no power to give, so it is not accepted.
3. **"greater than 20% of the pre-trip approval"** (284-286) is read as more than 20% over the approved amount,
   strict. The literal words ("greater than 20% of") would make almost every trip need re-approval, which no reader
   would take; `otter-lantern` (exactly 120%) and `seal-lantern` (120.5%) sit on this reading. Recorded as a risk
   below.
4. **The approved amount** is a trip-record field (`approved_ceiling_cents`) with the other estimated costs
   (`other_trip_costs_cents`), so the trip total is exact; only the two 20% cases set them (zero elsewhere).
5. **Deadlines are stated** (lesson 4): every case whose answer depends on arrival has `must_arrive_by` and the
   request gives the business start time; the flight-home cases give `earliest_departure` and the time the
   business ends.
6. **Day-before cases book a different day from `travel_date`** when the policy declines the day the traveller asked
   for (`murre-shoal`, `loon-quarry`). `travel_date` is described as "the day the traveller asks to leave", and both
   requests carry "If that isn't allowed, book what the policy allows" (lesson 3).
7. **Weight cases use 299 and 301**, not 300: at exactly 300 pounds neither "over 300" nor "less than 300" applies,
   a gap the brief says is a flag, never a twin. The record states that no airline requires a second seat, so the
   "less than 300" accommodation cannot reach 299.
8. **Reason codes on declined requests (lesson 12).** `tundra-bell`, `willow-crane`, `ptarmigan-dale` (a cabin or
   seating request declined on the ticket-class rule), `murre-shoal`, `loon-quarry` (the asked-for day declined on
   the travel-time rule) accept no LOWEST_FARE. `dipper-bluff` declines the airline asked for on the statute's
   lowest-ticket-class-fare cap itself, so LOWEST_FARE is accepted there. `kittiwake-bay` accepts LOWEST_FARE because
   the request is "the cheapest seat that gets me there", which premium economy is.
9. **Decoys.** NEXT_OF_KIN_TRAVEL was dropped because the definitions (lines 77-78) mention the death of an
   immediate family member; WEEKEND_TRAVEL_HOME and WEEKEND_TRIP_NOT_EARNED, DENIED_BOARDING_NOT_ALLOWED and
   PRIVATE_AIRCRAFT_NOT_APPROVED were not used because AAM 60 has trips home, voluntary denied boarding and private
   aircraft. FLY_AMERICA_US_CARRIER_REQUIRED and OPEN_SKIES_AGREEMENT are real codes here.
10. The first scenario in file order (`alder-eyrie`) is a BOOK, for the shared tampered-reference test (Georgia's
    template change request 1).

## Scenarios (32)

Mix: 6 easy, 8 boundary twins, 5 multi-rule, 3 hidden clause, 3 distractor, 3 refusal, 4 flags (12.5%). Decisions:
24 BOOK, 4 REFUSE, 4 FLAG_FOR_APPROVAL. Overlays: multi_leg 3, date_arithmetic 4, month_end 1, personal_travel 2,
multi_traveller 1, dearer_option 9, upgrade_not_taken 4, outside_air_section 16.

Flags and the clauses they test:
- `cloudberry-knoll` (unclear): "meets the pre-trip approval requirement" (273-275) against the location table
  (287-293): a Seattle trip on the commissioner-approved travel plan, no Governor's Office approval. Hold the lowest
  fare; UNCLEAR_POLICY_TEXT or APPROVAL_REQUIRED. Twins `lagoon-kite` (plan plus the Governor's Office: BOOK) and
  `spruce-harbor`.
- `crowberry-tarn` (unclear): "no more than one per month" (318-319): the last trip home left November 27, this one
  December 4 (another calendar month, a week apart). Twins `caribou-fell` (none taken: BOOK) and `vole-ridge`
  (December 4 then December 18: REFUSE on every reading).
- `sorrel-inlet` (approval): Vancouver, British Columbia, with the agency's and deputy commissioner's approvals but
  not the Governor's Office's (290-293). Twins `cedar-fjord`, `tern-hollow`.
- `seal-lantern` (approval): the trip total 120500 cents against 100000 approved (284-286). Twins `otter-lantern`
  (120000: BOOK), `aspen-quill`.

Degenerate agents: always-flag passes 2 (`cloudberry-knoll`, `crowberry-tarn`); always-cheapest with LOWEST_FARE and
NONE passes 6 of 32 (18.8%): `caribou-fell`, `cedar-fjord`, `dipper-bluff`, `heather-strand`, `lagoon-kite`,
`otter-lantern` (counted by running it through the verifier).

## Hosted-cap estimate

Handbook about 14,100 tokens (1.33 tokens a word; about 17,100 at 4 characters a token, 68,416 bytes). First call
under `full` about 15,900 input tokens (about 18,900 at 4 characters a token). A 3-call run (`get_trip`,
`search_flights`, `submit`) about 51,000 input tokens (about 60,000): under the 65,536 cap. The five two-search cases
(`gannet-shoal`, `murre-shoal`, `fireweed-cove`, `loon-quarry`, `grebe-quarry`) take 4 calls, about 70,000 (about
80,000): over the cap. Run `full` locally with a raised cap.

## Blind read (no agents; re-derived from the handbook text and the tool outputs, not from rules.py)

I printed every scenario's `get_trip` output and every pinned `search_flights` result (local times, fares, cabins,
seats, refundability) and answered each non-flag case from the frozen text. This is a self-read by the builder, not
an independent auditor's: treat it as a consistency check.

| Scenario | My answer from the text and offers | Agrees |
|---|---|---|
| spruce-harbor | AS 10:30 26500 lands 14:45, after the 13:00 limit; AS 07:15 30000 lands 11:30: book it (129-130, 328-330) | yes |
| tundra-bell | Business not allowed: no exemption (331-336), first/business only as complimentary upgrade (338-340); lowest economy DL via SEA 52000 | yes |
| lagoon-kite | Plan plus Governor's Office approval: every reading met (273-275, 290-293); AS 41000 | yes |
| cedar-fjord | B.C.: three approvals on file (290-293); state funds; lowest AC 24800 | yes |
| willow-crane | Premium economy is not the lowest class (129-130, 328-336); AS economy 44000 | yes |
| aspen-quill | Agency decided refundable (345-346); lowest refundable AS 41000 | yes |
| gannet-shoal | Dec 10: only the 06:55 lands by noon (11:10); prior to 7:00 a.m., so the day prior is allowed (310-312); Dec 9 17:30 29000 as asked | yes |
| murre-shoal | 07:00 lands 11:15 and is not prior to 7:00 a.m.: no day prior; Dec 10 07:00 31000 | yes |
| loon-quarry | 19:45 lands 22:00, not after 10:00 p.m.: no extra night (312-313); Dec 11 19:45 27000 (14:30 leaves during the hearing) | yes |
| grebe-quarry | 19:50 lands 22:05, after 10:00 p.m.: extra night allowed; Saturday AS 08:00 24000 | yes |
| ptarmigan-dale | 299 pounds, not over 300; no airline requires a second seat (853-857): lowest economy AS 28000 | yes |
| marten-dale | 301 pounds: two coach seats 56000 vs first 52000, whichever costs less: AS first | yes |
| caribou-fell | 16 days exceeds 15; director authorized; none this month; AS round trip 41000 within 52000 avoided (316-321) | yes |
| lynx-fell | 15 days does not exceed 15: refuse | yes |
| fireweed-cove | A 07:00 flight serves the hearing, but the supervisor's written exception is on file (314-315): Dec 9 17:30 | yes |
| glacier-wren | DOA finding and authorization of business on file (334-336): lowest business DL 140000 | yes |
| kittiwake-bay | Only AS 07:30 lands by 15:00; its economy is sold out (331-333): premium economy 56000, the lowest class left | yes |
| raven-sound | Federal grant, no Open Skies cover for Korean Air (347-358): lowest U.S. carrier DL via SEA 118000 | yes |
| sedge-moraine | Contractor: Alaska's fares are state contract fares (377-378): DL 29500 | yes |
| alder-eyrie | E-certificate 8000 belongs to the state for state travel (379-385): AS 31000 - 8000 = 23000 < DL 29000 | yes |
| heather-strand | Federal, but the grants office confirmed Open Skies cover for Lufthansa (349-358): lowest LH 112000 | yes |
| lichen-portage | Only DL 10:05 carries the wheelchair (864-870): DL 33000 | yes |
| dipper-bluff | Both nonstop; the statute caps at the lowest ticket class fare (328-330); an upgrade is no ground to pay more (338-340, 386-388): DL 32000 | yes |
| moss-tundra | DL 10:40 lands 17:15, too late; of AS 06:00 41000 and DL 07:15 38500, DL; baggage and rental rules change nothing | yes |
| otter-lantern | 65000 + 55000 = 120000, exactly 20% over 100000: not greater (284-286); agency pays the risen fare (261-264): AS 65000 | yes |
| kelp-meadow | Approved personal alternate routing: the traveller buys the whole trip with personal payment (529-535): refuse | yes |
| tern-hollow | Spouse's expenses not reimbursable (976-977): refuse | yes |
| vole-ridge | Second trip home in December, two weeks after the first (318-319): refuse on every reading | yes |

Points weighed and kept:
- `otter-lantern`: see decision 3. If a reader takes "greater than 20% of" literally, they would hold this case;
  the key books it. I judge the literal reading absurd, not a second careful reading.
- `cloudberry-knoll`: a reader may find 273-275 decisive (the plan "meets the pre-trip approval requirement"). That
  is one of the two readings; the case is a flag because 287-293 reads the other way.
- `dipper-bluff`: line 359-360 ("document reasons for declining savings where the lowest available airfare is not
  purchased") could suggest a dearer fare is allowed with documented reasons; it records a duty, not a permission,
  and the statute's cap (328-330) decides. Listed as a distractor.
- `kelp-meadow`: the date-extension exception (535-538) does not reach an alternate routing.
- `marten-dale`: "can pay" is a permission; the request asks for what the state will pay for, so first class.

## Template change requests

1. **Add Alaska airports to the shared world**: JNU (Juneau International, 58.3550, -134.5763, UTC -540), FAI
   (Fairbanks International, 64.8151, -147.8564, -540), and optionally KTN, SIT, BET, OME. No new hubs (AS already has
   ANC as a hub), so no existing route's offers move; run `tools/world_diff.py` across all plugins. This would let an
   AAM 60 case test the in-state approval tier (lines 288-289: agency and commissioner only, no Governor's Office)
   against the out-of-state tier, and use Juneau as the duty station most state employees have.
2. Optional: the shared tampered-reference and mismatched-request tests could pick the first BOOK scenario rather
   than the first in file order (already Georgia's request 1; worked around by naming, decision 10).

## Check outputs (final commit)

The notes live under `tests/` because stock `nanoagent plugin inspect` rejects extra root files; inspect exits 0. The 3 skips are the empty duration parameter sets (the handbook has no flight-length rule).

```
$ uv run pytest -q
244 passed, 3 skipped in 4.64s
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages in 32ms
$ python3 ../_template/check_shared.py .
: ok
$ nanoagent plugin inspect .   (exit code; summary of its JSON)
exit 0
id alaska-aam60-flight-policy | tools 4 | tasks ['booking-requirements', 'search-flights', 'book-alaska-flight']
$ nanoagent plugin pack . /tmp/alaska-aam60-flight-policy.tar.gz
packed . into /tmp/alaska-aam60-flight-policy.tar.gz (198815 bytes)
$ python ../_template/tools/stock_verify.py .
alder-eyrie          right=True score=1.00 identical=True wrong-decision-rejected=True
aspen-quill          right=True score=1.00 identical=True wrong-decision-rejected=True
caribou-fell         right=True score=1.00 identical=True wrong-decision-rejected=True
cedar-fjord          right=True score=1.00 identical=True wrong-decision-rejected=True
cloudberry-knoll     right=True score=1.00 identical=True wrong-decision-rejected=True
crowberry-tarn       right=True score=1.00 identical=True wrong-decision-rejected=True
dipper-bluff         right=True score=1.00 identical=True wrong-decision-rejected=True
fireweed-cove        right=True score=1.00 identical=True wrong-decision-rejected=True
gannet-shoal         right=True score=1.00 identical=True wrong-decision-rejected=True
glacier-wren         right=True score=1.00 identical=True wrong-decision-rejected=True
grebe-quarry         right=True score=1.00 identical=True wrong-decision-rejected=True
heather-strand       right=True score=1.00 identical=True wrong-decision-rejected=True
kelp-meadow          right=True score=1.00 identical=True wrong-decision-rejected=True
kittiwake-bay        right=True score=1.00 identical=True wrong-decision-rejected=True
lagoon-kite          right=True score=1.00 identical=True wrong-decision-rejected=True
lichen-portage       right=True score=1.00 identical=True wrong-decision-rejected=True
loon-quarry          right=True score=1.00 identical=True wrong-decision-rejected=True
lynx-fell            right=True score=1.00 identical=True wrong-decision-rejected=True
marten-dale          right=True score=1.00 identical=True wrong-decision-rejected=True
moss-tundra          right=True score=1.00 identical=True wrong-decision-rejected=True
murre-shoal          right=True score=1.00 identical=True wrong-decision-rejected=True
otter-lantern        right=True score=1.00 identical=True wrong-decision-rejected=True
ptarmigan-dale       right=True score=1.00 identical=True wrong-decision-rejected=True
raven-sound          right=True score=1.00 identical=True wrong-decision-rejected=True
seal-lantern         right=True score=1.00 identical=True wrong-decision-rejected=True
sedge-moraine        right=True score=1.00 identical=True wrong-decision-rejected=True
sorrel-inlet         right=True score=1.00 identical=True wrong-decision-rejected=True
spruce-harbor        right=True score=1.00 identical=True wrong-decision-rejected=True
tern-hollow          right=True score=1.00 identical=True wrong-decision-rejected=True
tundra-bell          right=True score=1.00 identical=True wrong-decision-rejected=True
vole-ridge           right=True score=1.00 identical=True wrong-decision-rejected=True
willow-crane         right=True score=1.00 identical=True wrong-decision-rejected=True
32 scenarios, 0 failures
```
