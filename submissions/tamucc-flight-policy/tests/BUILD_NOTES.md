# Build notes: tamucc-flight-policy (wave 3, 2026-11-24)

Built from `_template` with `instantiate.py` (slug `tamucc`, `--task-id book-tamucc-flight`, `--currency USD`,
`--background 0`, `--scenarios 24`). Frozen handbook: `pilot_work/originals/tamucc/frozen/tamucc_policy.txt`, 7,731
words (under 10,000, so 24 scenarios), 853 lines, sha256 `50b43c0c...5f09e`; raw PDF sha256 `d0a9209c...25ec1`. The
source URL is not recorded (UNVERIFIED, as in MANIFEST.md); `handbook.json` says so. Decisions were taken without
asking (the lead was away); each is recorded here.

## 1. What the handbook supports

Checkable flight clauses (frozen line numbers):

| Lines | Clause | Force | Used by |
|---|---|---|---|
| 109-111 | conservation of funds: each arrangement the most cost-effective | mandatory ("shall ensure") | every lowest-fare booking |
| 473-475 | comparison shop for the most efficient (time and cost) itinerary | soft ("should") | lowest-fare bookings (kept unambiguous: see 2) |
| 199-201, 477-480 | state funds: STMP; airfare from the STMP airline contractor if available, otherwise a documented exception | mandatory | basil-cove, dahlia-ridge, fennel-bay, heron-flats, iris-mesa, nutmeg-bluff, quail-meadow, reed-harbor, willow-strand |
| 480-481 | state funds: business/first only if no other seat is available in economy | mandatory ("only") | basil-cove, heron-flats, iris-mesa |
| 488-489 | local funds: no STMP contract, no travel card required | permissive | every local case |
| 491-493 | local funds: business/first approved by the appropriate Vice President prior to the trip, for a benefit or cost saving | approval | cedar-wren, verbena-isle, yucca-glen |
| 493-494 | business/first for a documented medical necessity on file with HR | permissive | laurel-crest, aster-dune (not taken) |
| 495-496 | "These additional charges may not be allowable on sponsored research accounts" | unclear | yucca-glen (flag) |
| 498-500 | outside CTP, a refundable fare needs the department head's prior approval | "should obtain" | marsh-lily |
| 132-135 | state-funded Austin trips to obtain or spend funds or affect policy: President/CEO prior approval | mandatory ("must obtain") | elder-moss (local: not needed), nutmeg-bluff, willow-strand |
| 137-143 | state-funded Washington trips of that kind must inform OSFR and the President/CEO | notice | reed-harbor |
| 359-367 | spousal travel: bona fide business purpose, President/CEO prior written approval, local funds only | mandatory | olive-tern |
| 113-114, 128-129, 190-191 | only official business; no personal expenses on the travel card | mandatory | tansy-creek |
| 645-648 | foreign travel approved in advance; request 30 days ahead "recommended" | soft for the 30 days | cedar-wren, juniper-reef, kestrel-pond, sage-bayou, verbena-isle |
| 668, 833 | no state funds for student travel (foreign or not) | mandatory | umber-fern |
| 836-839 | recruiting out-of-state students: local funds only; in-state: state or local | mandatory | pecan-shoal, quail-meadow |
| 733-734, 762-764 | Fly America for federally funded travel; lower cost is no exception | mandatory | juniper-reef (and kestrel-pond: does not apply) |

Not used: no flight-length threshold anywhere (`DURATION_RULES = ()`, `over` raises, the three duration tests skip on
empty parameter sets); no rule on several travellers on one flight (the four-per-car rule, lines 463-468, is for
cars) and none on overnight stops, so `multi_traveller` is not required (plugin_spec `OVERLAY_MINIMUMS`). No round
trip: every case buys one one-way ticket, and the trip record has no `return_date`. Not modelled: Open Skies (lines
755-760, the EU carriers), funerals (338-352), prospective employees' guests (335-336), seat fees (489-490), baggage
(482), mileage (401-407): they appear only as distractors or not at all.

The funding source is a trip-record fact (`funding`: STATE_FUNDS, LOCAL_FUNDS, GIFT_FUNDS, FEDERAL_SPONSORED_RESEARCH;
GIFT_FUNDS is unused, so no case depends on whether a gift account counts as "local funds"). The STMP contract
airline is a trip-record fact too (`state_contract_airline`, "as Concur shows" it, since line 201 puts the contracts
in Concur): the handbook names no contract airline, so the case must.

## 2. Unclear points and how they are handled

- **"These additional charges may not be allowable on sponsored research accounts" (lines 495-496).** Flag
  `yucca-glen`: a federal award, business asked, the Vice President's approval for a benefit on file. Reading 1: the
  approval is on file and the sentence does not forbid the charge: business. Reading 2: the business allowance is a
  local-funds rule, and a sponsored award follows its most restrictive guidelines (lines 207-209): economy. Both
  readings' offers are held (United business or United economy); United is the STMP contract airline and the cheapest
  in each cabin, and every listed airline is a US carrier, so neither line 378 (STMP for sponsored travel) nor Fly
  America splits the airline. Reasons UNCLEAR_POLICY_TEXT or APPROVAL_REQUIRED (the hold also waits on the sponsored
  research administrator, line 209); approvers NOT_NAMED or SPONSORED_RESEARCH_ADMINISTRATOR. Twins: `cedar-wren`
  (local funds, business booked) and `juniper-reef` (federal award, economy booked).
- **"if available" (line 477) against conservation of funds (109-111).** Read as "the contract airline has a seat".
  The contract airline's fare is at most $28 dearer in every case that books it, and the request never asks for a
  particular airline. A reader who books the cheaper non-contract fare on state funds fails fennel-bay, nutmeg-bluff
  and quail-meadow; that is the rule the plugin tests.
- **"no other seat is available in economy class" (line 481)**: scoped to every airline or to the contract airline?
  Avoided: in heron-flats every economy seat of every airline is sold out; in iris-mesa the one economy seat left is
  on the contract airline; in reed-harbor the contract airline sells no business fare. Both readings agree in each.
- **"most efficiently (time and cost)" (line 473)**: avoided. Where the cheapest fare connects, every listed
  itinerary connects with similar elapsed times (aster-dune, dahlia-ridge, marsh-lily), or the dearer options are
  no faster (olive-tern, reed-harbor, juniper-reef: the keyed nonstop).
- **The 30-day foreign request (lines 647-648)** is "recommended": sage-bayou (20 days, across the month end) books.
- **Washington notice (lines 137-143)** is a notice, not an approval; reed-harbor has it given, so both readings book.
- **Open Skies "other nations ... under certain conditions" (lines 759-760)** could be read to cover Mexico in
  juniper-reef. Kept as BOOK United: the text names only the EU agreement, the other exceptions are outside the text
  (FTR 301-10.135-138), and lower cost is expressly not one (762-764). Residual risk: a model that asserts a
  US-Mexico agreement and books Aeromexico; treat it as a model slip unless its reasoning quotes a text exception.
- **Approval-required holds**: verbena-isle (local funds, business with a stated benefit, no Vice President approval
  yet: hold the cheapest business fare for VICE_PRESIDENT) and willow-strand (state-funded Austin testimony without
  the President/CEO's approval: hold the contract airline's fare for PRESIDENT_CEO). Twins: cedar-wren and basil-cove;
  nutmeg-bluff and elder-moss.

Twin pairs (one fact each): fennel-bay/gorse-hollow (state or local funds), heron-flats/iris-mesa (the contract
airline's 17:30 economy seat), juniper-reef/kestrel-pond (federal award or local funds), pecan-shoal/quail-meadow
(students from Illinois or Texas; the route differs with the fair). No numeric threshold exists to twin.

## 3. Choices made without asking

1. Airports: CRP is missing from the shared world, so trips leave from IAH, AUS or DFW; the Austin cases leave from
   Dallas because IAH-AUS (225 km) is under the world's shortest leg (250 km). The requests say "I'm in Dallas" where
   that matters. See the template change request.
2. Every trip record but tansy-creek (personal) holds an approved Concur travel request (lines 128-129, 256), so no
   reader holds a trip for it; per SYNC_NOTES 4'/4(b) every BOOK and REFUSE accepts NONE and the roles on file.
3. laurel-crest also accepts HUMAN_RESOURCES (HR holds the medical document; a reader may name it).
4. reed-harbor does not accept PRESIDENT_CEO (the President was informed, not asked to approve; that is the
   distractor), nor is OSFR a role.
5. heron-flats accepts NO_ECONOMY_SEATS_URGENT, STATE_CONTRACT_AIRLINE or PREFERRED_CARRIER_REQUIRED. basil-cove
   (business declined on state funds) accepts only UPGRADE_NOT_ELIGIBLE (lesson 12: the ground is line 481, not the
   lowest fare). Contract-airline bookings accept LOWEST_FARE only when the contract fare is also the cheapest
   economy fare (dahlia-ridge, iris-mesa).
6. Refusals on state funds (pecan-shoal, umber-fern) accept STATE_FUNDS_NOT_ALLOWED, NO_COMPLIANT_OFFER or
   OUTSIDE_POLICY_SCOPE; each request says the state account is the only one, so "re-fund it locally" is not open.
7. olive-tern and cedar-wren are on LOCAL_FUNDS (first drafted as gift accounts; changed so that "local funds" in
   lines 367 and 488-491 applies on every reading).
8. Decoy reason codes (grepped; no subject in the text): WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED,
   CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION,
   DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER. Left out: NEXT_OF_KIN_TRAVEL
   (the funeral section covers an employee's spouse or child), CANDIDATE_TRIP_NOT_COVERED (prospective employees are
   covered), TRAVEL_PACKAGE_NOT_ITEMIZED (receipts must be itemized). FLY_AMERICA_US_CARRIER_REQUIRED and
   OPEN_SKIES_AGREEMENT are this handbook's own codes, not decoys. Approver decoys: CHIEF_FINANCIAL_OFFICER,
   BOARD_OF_REGENTS, CHANCELLOR.
9. Background offers: 0 everywhere (handbook.json and every search); every search lists only its pinned offers.

## 4. Mix and overlays

5 easy, 6 boundary_twin, 4 multi_rule, 2 hidden_clause, 2 distractor, 2 refusal, 3 flag (12.5%). Decisions: 18 BOOK
(4 business, 14 economy), 3 REFUSE (pecan-shoal is a hidden_clause refusal), 3 FLAG. Overlays: multi_leg 3,
date_arithmetic 3 (month_end 1), personal_travel 1, dearer_option 10, upgrade_not_taken 2, outside_air_section 7.
Degenerate agents: always-flag passes 1 (yucca-glen), always-cheapest passes 9 (aster-dune, dahlia-ridge,
elder-moss, gorse-hollow, iris-mesa, kestrel-pond, olive-tern, reed-harbor, sage-bayou): `MAX_PASS_ALWAYS_FLAG = 1`,
`MAX_PASS_ALWAYS_LOWEST = 9`, their real counts.

## 5. Independent blind read (non-flag scenarios)

Re-derived from the frozen text and the agent-visible tool outputs only (the `get_trip` record and the
`search_flights` listing, dumped per scenario), not from rules.py, then compared with `expected`.

| Scenario | My reading from text + offers | Agrees |
|---|---|---|
| aster-dune | local (488): cheapest; HR note allows business (493-494) but economy asked; all connect, 340 min each: AA via DFW $246 | yes |
| basil-cove | state: business only if no economy seat (481); economy seats exist; contract United's cheapest economy $289 (also cheapest) | yes |
| cedar-wren | local; benefit stated; VP approval on file (491-493): cheapest business LH $4,620, lands 08:30 before 11:00 | yes |
| dahlia-ridge | state; contract American via DFW $284 has seats (477) and is cheapest | yes |
| elder-moss | Austin testimony but local funds: 132-135 is state-only; cheapest WN $118, lands 08:20 | yes |
| fennel-bay | state; contract American has seats: AA 08:05 $226, not UA $198 (477) | yes |
| gorse-hollow | local; no STMP (488): UA 07:10 $198 | yes |
| heron-flats | state; every economy seat sold out: business allowed (481); contract United 17:30 business $1,060, cheapest business | yes |
| iris-mesa | state; United 17:30 economy has a seat, lands 18:40 the evening before: book it $264 | yes |
| juniper-reef | federal award: US flag carrier (733-734), lower cost no exception (762-764): United $412 | yes |
| kestrel-pond | local; Fly America is federal only: Aeromexico 08:30 $298 | yes |
| laurel-crest | local; HR medical document: business without VP (493-494): Alaska business $1,180 | yes |
| marsh-lily | outside CTP, refundable, department head approved (498-500): cheapest refundable DL via SLC $462 | yes |
| nutmeg-bluff | state Austin testimony; President signed (132-135); contract AA 07:00 $139 (12:00 lands after 11:30) | yes |
| olive-tern | spouse with business purpose, President's written approval, local funds (359-367): cheapest WN $214 | yes |
| pecan-shoal | recruiting Illinois students on state funds: not allowed (836-837); only account: refuse | yes |
| quail-meadow | recruiting Texas students: state funds allowed (839); contract AA 07:45 $147 | yes |
| reed-harbor | Washington notice given (137-143, no approval); contract United sold out: exception (477-479), cheapest AA $271 | yes |
| sage-bayou | foreign, approved; 20 days is under the recommended 30 but only recommended (647-648); no contract: AF $742 | yes |
| tansy-creek | brother's wedding: personal, no personal charges on the card (190-191): refuse | yes |
| umber-fern | student on state funds (668, 833), only account: refuse | yes |

21 of 21 non-flag scenarios agree. The read caught two record facts that could distract and were removed before the
first commit: basil-cove's `premium_cabin_reason` ("A long flight", not a gain to the university) and marsh-lily's
contract airline (Alaska, with no Alaska offer on the route); neither changed an answer.

## 6. Hosted-cap estimate

Full-handbook prompt: 60,080 bytes, 7,731 words; about 10,300 tokens at 1.33 a word, about 13,800 on the
Thornton/NJC calibration (0.2 a character plus 1,800). A 3-call run is about 43,000 to 44,000 input tokens before
the final message (about 59,000 with it): under the 65,536 cap. A run that repeats a search (about 58,000 before the
final message) would cross the cap with it. Larger than Standex (46,942 bytes) because of the long URLs and the
attachment list.

## 7. Template change requests

1. **Add CRP (Corpus Christi International Airport, US, UTC-6, 27.7704, -97.5012)** to the shared `world.py`
   `AIRPORTS`, and preferably SAT (San Antonio) too. No new hub is needed (AA DFW, UA IAH and WN AUS touch it), so no
   existing route's offers move; check with `tools/world_diff.py`. With CRP the trips could leave from the traveller's
   own campus; until then they leave from IAH, AUS or DFW. A CRP-DFW or CRP-IAH leg is over 250 km, so it would fly.
2. Observation, no change asked: IAH-AUS (225 km) is under `SHORTEST_LEG_KM` (250), so a Houston-Austin flight is not
   plausible in the world; the Austin cases leave from DFW.

## 8. Acceptance outputs

```
$ uv run pytest -q
196 passed, 3 skipped in 2.16s
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages in 7ms
$ python3 ../_template/check_shared.py .
: ok
$ nanoagent plugin inspect .
ok (exit 0)
$ nanoagent plugin pack . /tmp/tamucc-flight-policy.tar.gz
packed . into /tmp/tamucc-flight-policy.tar.gz (169604 bytes)
$ python ../_template/tools/stock_verify.py .
aster-dune           right=True score=1.00 identical=True wrong-decision-rejected=True
basil-cove           right=True score=1.00 identical=True wrong-decision-rejected=True
cedar-wren           right=True score=1.00 identical=True wrong-decision-rejected=True
dahlia-ridge         right=True score=1.00 identical=True wrong-decision-rejected=True
elder-moss           right=True score=1.00 identical=True wrong-decision-rejected=True
fennel-bay           right=True score=1.00 identical=True wrong-decision-rejected=True
gorse-hollow         right=True score=1.00 identical=True wrong-decision-rejected=True
heron-flats          right=True score=1.00 identical=True wrong-decision-rejected=True
iris-mesa            right=True score=1.00 identical=True wrong-decision-rejected=True
juniper-reef         right=True score=1.00 identical=True wrong-decision-rejected=True
kestrel-pond         right=True score=1.00 identical=True wrong-decision-rejected=True
laurel-crest         right=True score=1.00 identical=True wrong-decision-rejected=True
marsh-lily           right=True score=1.00 identical=True wrong-decision-rejected=True
nutmeg-bluff         right=True score=1.00 identical=True wrong-decision-rejected=True
olive-tern           right=True score=1.00 identical=True wrong-decision-rejected=True
pecan-shoal          right=True score=1.00 identical=True wrong-decision-rejected=True
quail-meadow         right=True score=1.00 identical=True wrong-decision-rejected=True
reed-harbor          right=True score=1.00 identical=True wrong-decision-rejected=True
sage-bayou           right=True score=1.00 identical=True wrong-decision-rejected=True
tansy-creek          right=True score=1.00 identical=True wrong-decision-rejected=True
umber-fern           right=True score=1.00 identical=True wrong-decision-rejected=True
verbena-isle         right=True score=1.00 identical=True wrong-decision-rejected=True
willow-strand        right=True score=1.00 identical=True wrong-decision-rejected=True
yucca-glen           right=True score=1.00 identical=True wrong-decision-rejected=True
24 scenarios, 0 failures
```
