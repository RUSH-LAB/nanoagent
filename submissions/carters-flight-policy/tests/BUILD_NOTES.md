# Build notes: carters-flight-policy

Built 2026-11-24 (wave 2) from the frozen handbook `pilot_work/originals/carters/frozen/carters_policy.txt`
(6,390 words, 628 lines, sha256 d3703bfa...cf171fa2; raw PDF ee45d4e3...0c70), by
`_template/instantiate.py --slug carters --task-id book-carters-flight --currency USD --background 0 --scenarios 24`.
24 scenarios because the text is under 10,000 words (EDGE_CASES 5.1). Built to SYNC_NOTES items 1-5 and the 4'
amendment (approver accept sets after the evening re-validation).

**Audit of 2026-11-24 (`tests/AUDIT_NOTES.md`) supersedes decision 4 (permissions the request has
already used), decision 12 (the baseline now passes 10) and the rows and blind-read lines of `amber-finch`,
`briar-cove`, `hazel-tor`, `plover-dune` and `tamarind-crest`.**

## Flight rules found (EDGE_CASES 5.5 step 1-2)

| Lines | Rule | Operator / force | Used |
|---|---|---|---|
| 27-28 | lowest cost alternative meeting business requirements | should | accepted section on lowest-fare books |
| 118-120 | lowest logical airfare; higher fare acceptable if the fare is more than 2 hours outside the desired arrival time | must; "more than" strict | twins `opal-thicket` / `plover-dune` |
| 122-124 | alternate airports if more than $200 less and within 60 miles | should; strict on $; "within" inclusive | twins `kestrel-moss` / `lupine-forge` (60 miles not tested at the edge) |
| 126-127 | connection (at most one) chosen if it adds no more than 2 hours; declinable if difference less than $200 | should + "may decline"; inclusive 2 h; strict $ | `hazel-tor` / `indigo-wharf` / `jade-pennant` |
| 129-131 | book 14 to 21 days ahead | should | soft: no scenario books more than 21 days ahead; two book under 14 and still buy |
| 133-135 | economy for all North American travel; no full-fare or upgrade; frequent flier never decides | must | `umber-vale`, `elm-quartz` |
| 137-139 | international: economy under 8 h, business acceptable over 8 h; exceptions CEO or CFO | strict both sides, gap at 480 | `fescue-harbor` / `garnet-spindle` / flag `yarrow-knoll` |
| 149-150 | non-refundable; refundable needs supervisor AND T&E Manager in advance | must | `marigold-sill` / flag `nettle-bay` |
| 165-166 | Chairman and CEO, President, CFO not on the same aircraft | may not | `quince-ledge` (all three, so both readings agree) |
| 168-174 | per-aircraft limits: board 3, executive officers 3, VPs of one department 5 | "not more than", inclusive | `tamarind-crest` (5 of one department: within) |
| 405-413 | spouse: business purpose and CFO pre-approval; personal participation not charged | only / cannot | refusal `willow-ember` |
| 415-416 | children's expenses are personal | not reimbursable | refusal `violet-cairn` |
| 570-571 | industry conferences / external training needing a fee or travel: SVP of HR and Talent Development | must | `rowan-gable` / flag `sorrel-mint` |

Not used: checked baggage (141-143), refunds from downgrades (145-147), cancellations (152-156), club and internet
fees (158-161), rail (230-231), Wi-Fi (539-541) appear only as distractors. No overnight-stop rule exists, so no
overnight scenario; the handbook has no round-trip rule, so every case is one way.

## Decisions taken without asking (recommended choice each time)

1. **Key-officer rule reading.** "The Chairman and Chief Executive Officer, President, and Chief Financial Officer may
   not travel aboard the same aircraft" may mean any two or all three. The only scenario puts all three on the flight
   (`quince-ledge`), where both readings agree; `rules.aircraft_problem` raises on exactly two.
2. **The 8-hour gap is the flag, not a twin.** 480 minutes is in neither "less than 8 hours" nor "over 8 hours", so
   `yarrow-knoll` is the hold and the twins sit at 479 and 481. The traveller insists on business there; in the twins
   the request says "business if the policy allows it, otherwise economy", so economy at 479 is not open to a "hold for
   a CEO/CFO exception" reading. The flag also accepts APPROVAL_REQUIRED beside UNCLEAR_POLICY_TEXT and every role
   the text sends questions or exceptions to.
3. **No scenario asks for business below 8 hours with someone's approval**, to avoid the conflict between "Exceptions
   ... approved by the CEO or CFO" (lines 138-139) and the general exception rule of lines 624-628 (the Controller,
   "and in some cases" the CFO or CEO). `rules.booking` raises on a cabin-exception sign-off.
4. **Permissions accept both answers.** "Higher fares are acceptable", "may decline the connection", and the
   alternate airport at a saving of $200 or less accept both the lowest fare and the dearer option; the twin across
   each boundary accepts one offer only.
5. **"Traveling time" added by a connection** = connection elapsed minutes minus nonstop elapsed minutes; the
   scenarios leave both at the same time, so arrival time differs by the same amount (no second reading).
6. **Arrival-window fairness.** The first draft of `opal-thicket` had the cheapest flight landing at 15:00 for a 14:00
   meeting, which a reader could call not "logical". The meeting was moved to 17:00 so the 2-hour rule alone decides.
7. **Hawaii.** Atlanta to Honolulu (`umber-vale`) is economy whether or not Hawaii counts as "North American travel":
   business is only for "employees traveling internationally" (line 137).
8. **Advance booking.** "should be booked at least 14 days ... no more than 21 days in advance" is soft. No case books
   more than 21 days ahead (a reader might wait); `amber-finch` (9 days, across November/December) and
   `quince-ledge` (13 days, across the year end) book anyway. `rules.solve` raises above 21 days.
9. **Approvers (SYNC_NOTES 4').** BOOKs resting on sign-offs on file (`marigold-sill`: supervisor + T&E Manager;
   `rowan-gable`: SVP of HR) accept those roles and NONE. Holds accept only the awaited role (`nettle-bay`:
   TE_MANAGER; `sorrel-mint`: SVP_HUMAN_RESOURCES). The coordinator's mid-build message applied this before any
   commit.
10. **Real names.** The handbook names its officers (as the source does). Trip records use invented names; the key
    officers' roles come from the `key_officer` field, not from the names.
11. **Decoys.** WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED,
    OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, CREATIVE_TICKETING, DOUBLE_BOOKING_PROHIBITED,
    PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, DENIED_BOARDING_NOT_ALLOWED, EXTENDED_TRAVEL_SAVINGS.
    Grepped: none of their subjects is in the text (COMPANION_TRAVEL_AUTHORIZED was dropped: section 12A has that
    rule).
12. **Degenerate baseline.** The always-cheapest agent passes 16 of 24 (`MAX_PASS_ALWAYS_LOWEST = 16`): many of this
    handbook's rules end at the lowest fare, and 4' accepts NONE on rowan-gable. The always-flag agent passes 1.

## Hosted-cap estimate

40,783 characters of policy: about 10,000 input tokens on the first call under `full` (0.2 a character + 1,800;
1.33 a word gives 8,500 for the policy). 3 calls per run (4 in the two alternate-airport cases): about 31,000 to
44,000 input tokens per run plus the final message, under the 65,536 cap.

## Template change requests

None needed. One note for the lead: the shared instruction text names one search; this plugin's task
instructions add "and once more for each other airport the trip record lists near where the traveller is going"
(only the handbook part of nanoagent.yaml, not a shared file).

## Check outputs (final commit)

```
$ uv run pytest -q
212 passed in 1.82s
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages in 4ms
$ python3 ../_template/check_shared.py .
: ok
$ nanoagent plugin inspect . | head -3
{
  "spec": "nanoagent.plugin/v0001",
  "id": "carters-flight-policy",
$ nanoagent plugin pack . /tmp/carters-flight-policy.tar.gz
packed . into /tmp/carters-flight-policy.tar.gz (163585 bytes)
$ python ../_template/tools/stock_verify.py .
amber-finch          right=True score=1.00 identical=True wrong-decision-rejected=True
briar-cove           right=True score=1.00 identical=True wrong-decision-rejected=True
cedar-plume          right=True score=1.00 identical=True wrong-decision-rejected=True
dahlia-spur          right=True score=1.00 identical=True wrong-decision-rejected=True
elm-quartz           right=True score=1.00 identical=True wrong-decision-rejected=True
fescue-harbor        right=True score=1.00 identical=True wrong-decision-rejected=True
garnet-spindle       right=True score=1.00 identical=True wrong-decision-rejected=True
hazel-tor            right=True score=1.00 identical=True wrong-decision-rejected=True
indigo-wharf         right=True score=1.00 identical=True wrong-decision-rejected=True
jade-pennant         right=True score=1.00 identical=True wrong-decision-rejected=True
kestrel-moss         right=True score=1.00 identical=True wrong-decision-rejected=True
lupine-forge         right=True score=1.00 identical=True wrong-decision-rejected=True
marigold-sill        right=True score=1.00 identical=True wrong-decision-rejected=True
nettle-bay           right=True score=1.00 identical=True wrong-decision-rejected=True
opal-thicket         right=True score=1.00 identical=True wrong-decision-rejected=True
plover-dune          right=True score=1.00 identical=True wrong-decision-rejected=True
quince-ledge         right=True score=1.00 identical=True wrong-decision-rejected=True
rowan-gable          right=True score=1.00 identical=True wrong-decision-rejected=True
sorrel-mint          right=True score=1.00 identical=True wrong-decision-rejected=True
tamarind-crest       right=True score=1.00 identical=True wrong-decision-rejected=True
umber-vale           right=True score=1.00 identical=True wrong-decision-rejected=True
violet-cairn         right=True score=1.00 identical=True wrong-decision-rejected=True
willow-ember         right=True score=1.00 identical=True wrong-decision-rejected=True
yarrow-knoll         right=True score=1.00 identical=True wrong-decision-rejected=True
24 scenarios, 0 failures
```

## Independent blind read (every non-flag scenario)

Re-derived from the handbook text and the `get_trip` / `search_flights` outputs only (dumped with the plugin's own
tools, background offers included), then compared with `expected`. Agree = my answer is in every accepted list.

| Scenario | My reading from the text and the offers | Agree |
|---|---|---|
| amber-finch | 06:30 Delta 18900 sold out; cheapest bookable non-refundable DL 09:00 21400 (4A). 9 days ahead: 4D "should", book now. | yes |
| briar-cove | AA via DFW 26800, one connection (70 min), traveller happy to connect: lowest logical fare. | yes |
| cedar-plume | Long international, traveller asks cheapest economy: KE 23:55 119500; business allowed but not asked. | yes |
| dahlia-spur | 805-minute nonstops, international over 8 h: business acceptable (4F), no approval needed; cheapest business NH 455000. | yes |
| elm-quartz | Frequent flier must not influence (4E): AF 91700, not Delta 98400. | yes |
| fescue-harbor | 481 > 480 nonstops: business acceptable; cheapest business KL 398000; approver NONE. | yes |
| garnet-spindle | 479 < 480: economy required; DL 86400 economy. | yes |
| hazel-tor | Connection elapsed 450 vs 330: adds 120 (not more than 2 h); difference 19999 < $200: traveller may decline: nonstop DL 41999 or UA 22000. | yes |
| indigo-wharf | Adds 120; difference 20000, not less than $200: connection UA 22000 only. | yes |
| jade-pennant | Adds 121 (> 2 h): connection not required; nonstop or connection. | yes |
| kestrel-moss | EWR 16 miles; saving 38900-18900 = 20000, not "more than $200 less": LGA or EWR. | yes |
| lupine-forge | Saving 20100 > 20000, EWR within 60 miles: EWR UA 18800. | yes |
| marigold-sill | Refundable with supervisor and T&E Manager approval (4I): cheapest refundable DL 17:00 31800; approvers supervisor/T&E (NONE also accepted under 4'). | yes |
| opal-thicket | AA lands 15:00, desired 13:00: exactly 2 h, not more: higher fare not acceptable; AA 19900. Review at 17:00 still met. | yes |
| plover-dune | AA lands 15:01: 121 min outside: higher fare acceptable: DL 11:00 26400 (lands 12:30) or AA 19900. | yes |
| quince-ledge | CEO and CFO on DL 2284; President makes all three (5A): next cheapest B6 09:30 21500. Executive officers = 3, within. | yes |
| rowan-gable | Industry conference, SVP HR approved (16F): cheapest WN 28700. | yes |
| tamarind-crest | 4 Merchandising VPs + traveller = 5, "not more than 5"; Marketing VPs do not count: DL 07:00 17600. | yes |
| umber-vale | Domestic (Honolulu): 4F applies only internationally; economy DL nonstop 64200 (cheaper than the LAX connection 69800). | yes |
| violet-cairn | Child's ticket: 12C personal, not reimbursable: REFUSE. | yes |
| willow-ember | Spouse joining for a holiday: 12B personal: REFUSE. | yes |

Flags (not blind-read, by the brief): `yarrow-knoll` (480 gap), `nettle-bay` (T&E Manager missing), `sorrel-mint`
(SVP of HR missing).

Unsure: (a) whether a model will search EWR in the alternate-airport cases (the instructions tell it to search each
airport the record lists); (b) `kestrel-moss` accepts LaGuardia although line 122 alone ("should use alternate
airports, when the fare is the least expensive option") would favour Newark; the reader who prefers Newark passes
too; (c) the always-cheapest baseline at 16 of 24 is higher than wave 1's.
