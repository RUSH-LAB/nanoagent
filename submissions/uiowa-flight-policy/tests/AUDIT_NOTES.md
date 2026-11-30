# Audit notes: uiowa-flight-policy (2026-11-25)

This file is under tests/ because stock `nanoagent plugin inspect` rejects extra files at the plugin root.

This is an independent audit of the build at 615d063, done to `pilot_work/tier_plan/build/WAVE3_AUDIT_BRIEF.md`. I read
the frozen handbook (`src/plugin/data/policy.txt`, the University of Iowa Travel Manual updated 7/9/2019; the airfare
rules are lines 89-133, plus lines 77-83 and 442) and re-derived every answer from it and from what the agent sees
(`get_trip` and every pinned `search_flights` result, background offers included). I did not use `rules.py` to get the
answers. I then compared each answer with every accept set (decision, offer, cabin, reason, approver, clause).

**Verdict: pass after fixes.** The key is right on all 24 scenarios. No decision, offer, fare or offer id changed. The
three flags are sound. The fixes widen two accept sets, make one hold clearer in its trip record, and make one
record's wording plainer.

## Every scenario, re-derived

| Scenario | My answer from the text | Key | Notes |
|---|---|---|---|
| amber-larch | coach (91), lowest buyable fare WN $204 (UA $189 is sold out) (97) | agrees | |
| birch-quoin | foreign travel follows the domestic rules (442); BA coach $612; every flight lands Feb 9, symposium Feb 10 | agrees | |
| cedar-plume | physician's letter = documented medical reason (95-96); lowest business AA $1,090 | agrees | |
| dahlia-fen | coach AA $242; the traveller's own-miles upgrade costs the University nothing (91-93) | agrees | |
| ember-sill | coach asked; the medical note permits business but does not require it; AS $231 | agrees | |
| flint-harrow | Economy Plus UA $236 = lowest coach $236: no additional cost (91-93); book it as asked | agrees | LOWEST_FARE added (defect 2) |
| gorse-thimble | Economy Plus $237 > $236: additional cost; coach UA $236 | agrees | twin differs only in the $1 |
| heron-calyx | Travel Office approved business in advance (95-96); lowest business JAL $3,950 | agrees | |
| iris-mortar | the chair's sign-off is not the Travel department's; no medical reason or contract; coach UA $980 | agrees | twin differs only in the signer |
| juniper-wold | land by 12:00: DL via DTW lands 11:55 at $178, the lowest (97) | agrees | |
| kelp-orrery | DL lands 12:05 and AA 13:00, both late; UA $246 lands 11:15 | agrees | twin differs only in the DL time |
| linden-quay | medical (95-96); land by 14:00: AA via DFW 15:15 and AA nonstop 14:40 are late; UA business $1,120 | agrees | |
| maple-tor | Travel Office approval; LH business $3,780 < UA $4,100 (97); United declined on the lowest-fare rule | agrees | LOWEST_FARE beside LOYALTY_PROGRAM_PREFERENCE is right |
| nutmeg-spire | the dean's own cabin sign-off is self-approval (77-79) and not the Travel department (95-96); coach UA $274 | agrees | |
| oriel-sumac | the manual has no long-flight ground; coach KE $1,120 | agrees | |
| pebble-rowan | keynote agreement = "contractual agreements (i.e., speaker)" (95-96); lowest business AA $910 | agrees | |
| quill-basin | the ticket goes to San Diego, the business destination, for the business; the vacation is in San Diego too; no personal leg (129-133); AS $254 | agrees | record wording made plainer (defect 4) |
| russet-ivy | "usually 14-21 days" is advice (97-98); the cash-advance timing (163-164) is not an airfare rule; DL $214 | agrees | |
| saffron-tallow | even 7% off Delta's $219 is about $204, above UA $168 (101, 97) | agrees | |
| sorrel-brine | Orlando is not the business destination (Boston): personal leg, employee pays (129-133): REFUSE | agrees | |
| thyme-ledger | Los Angeles is not the business destination (Las Vegas): personal leg: REFUSE | agrees | |
| umber-vetch | Travel Office approval asked for and awaited; hold the lowest business fare, ANA $4,300 | agrees | TRAVEL_OFFICE_APPROVAL added (defect 3) |
| vellum-crest | the dean's own trip approval is void (77-79); hold the lowest coach fare AA $218 for his superior | agrees | record made clearer (defect 1) |
| wicker-moss | business $318 = coach $318: 91-93 and 95-96 conflict; hold either | agrees | genuine flag (below) |

Other checks:

- The decline sentence ("When you book something other than what the traveller asked for, the reason code gives why
  their request is declined.") is in the task instructions after the conventions line.
- Declined requests accept only the specific codes (gorse-thimble, iris-mortar, nutmeg-spire, oriel-sumac). maple-tor
  and saffron-tallow decline an airline on line 97 itself, so they keep LOWEST_FARE.
- Every request that names a cabin or airline the policy may refuse has a fallback ("otherwise coach", "if that isn't
  allowed, book what the policy allows"). Every case states when the business starts, or gives a `must_arrive_by`.
- No request repeats rule wording. Only the alternates the record names are searched (one search per case).
- `handbook.json` already had `raw_pdf_sha256` (`b9790577...7fe7a0`) and `frozen_on` (2026-11-24). Nothing to fill.

## Defects found and fixed

| # | Scenario | Problem | Fix |
|---|---|---|---|
| 1 | vellum-crest | The dean "approved the trip myself, so go ahead and book". Lines 82-83 say "approved in workflow in advance of the trip", not "before booking". So a reader could fairly buy the ticket now and let the Vice-President approve before the trip. The record held no pending approval, so nothing showed that the ticket waits. The grader accepts only one decision, so this would be a false failure. | The record gets a second TRIP sign-off: VICE_PRESIDENT Kevin Lund, "Approval of the trip in the University's workflow; no answer yet", `given: false`. The case still tests lines 77-79: an agent that counts the dean's own approval as valid still books. The hold now has the same shape as umber-vetch's (a named approval, still awaited). `rules.solve` and `self_approved` accept an awaited VP trip approval only beside a self-approval. Accept sets unchanged. |
| 2 | flint-harrow | The Economy Plus fare ties the lowest coach fare, so the booked offer is itself the lowest available fare (line 97). The ground for allowing it ("no additional cost", 91-93) is measured against that same fare. A careful reader could cite LOWEST_FARE, and this is a granted request, not a declined one, so lesson 12 does not exclude it. | LOWEST_FARE is accepted beside UPGRADE_AT_NO_COST and PREMIUM_ECONOMY_ALLOWED. Baseline: the always-cheapest agent takes the coach offer listed first in the tie, so it still fails. If it took the premium offer it would pass, which would make the worst case 9 of 24 (37.5%), still under 40%. |
| 3 | umber-vetch | The hold waits for the Travel department's advance approval (95-96), and the handbook's own code for that ground is TRAVEL_OFFICE_APPROVAL. A careful flagger could give it as the reason. | TRAVEL_OFFICE_APPROVAL is accepted beside APPROVAL_REQUIRED. The always-flag baseline (UNCLEAR_POLICY_TEXT, NOT_NAMED) is unaffected. |
| 4 | quill-basin | There was a risk of a refusal because vacation days are attached. The record already said "Stays in San Diego", but did not say that there is no other stop or that the flight home is outside this request. | `personal_plans` now reads "Stays on in San Diego itself on vacation from January 15 to 17, going nowhere else, then flies home; the flight home is booked separately and is not part of this request". It does not borrow the rule's words. The request is unchanged. |

README's scenario table and flag paragraph follow defects 1-3.

## Builder's unsure list, settled

- **vellum-crest (hold vs book now):** I judge booking now weakly defensible on the letter of 82-83. The ticket is
  charged within 24 hours and is normally non-refundable (98-99), and a trip must be set up before any travel charge
  (81-82). So the hold is the better answer, but not the only one a careful reader could give on the old record. I
  reworked the record (defect 1) rather than accepting BOOK, because the grader takes a single decision.
- **wicker-moss (genuine two-reading flag?):** yes. Lines 91-93 name business class among the upgrades "allowed only
  if there is no additional cost". A business fare at the coach price meets that test, and flint-harrow applies the
  same reading to Economy Plus. Lines 95-96 allow "First or business class charges" only on three grounds. That reads
  either as covering any business fare (so book coach) or as covering business that costs extra (so book business). The
  parenthetical about frequent-flier coupons gives examples, not the only way to upgrade. The text sets no order
  between the two sentences. Both offers are accepted on the hold, so only a confident BOOK of either reading fails.
  Kept as built.
- **quill-basin (refusal risk):** the definition in line 129 ("a destination other than the primary business
  destination") does not apply. The ticket is one way to the business destination the day before the meeting.
  BOOK is clear. The record wording was tightened (defect 4).
- **flint-harrow (LOWEST_FARE):** accepted (defect 2).

Also considered and left alone:

- oriel-sumac does not accept LONG_FLIGHT_CONDITION_NOT_MET. That code means a condition exists and was not met,
  and this manual has no long-flight condition.
- Business bookings (cedar-plume, linden-quay, heron-calyx, pebble-rowan) accept only the cabin ground, not
  LOWEST_FARE. The reason a business ticket is bought is the ground.
- In iris-mortar the request says "Business class has been approved". The record shows that the chair gave it, and
  "the Travel department" (95-96) is clearly the Travel Office, so the key is fair.

## Baselines

Always-cheapest (cheapest seat, LOWEST_FARE, NONE): **8 -> 8** of 24 (33%). Always-flag: 1 -> 1. `MAX_PASS_ALWAYS_LOWEST`
stays 8.

## Acceptance outputs (after the fixes)

```
$ uv run pytest -q
196 passed, 3 skipped          (the 3 skips are the empty duration cases; BUILD_NOTES' "211 passed" was stale: HEAD
                                also gives 196 passed, 3 skipped)
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages in 5ms
$ python3 ../_template/check_shared.py .
: ok                            (no DIFFERS)
$ nanoagent/.venv/bin/python ../_template/tools/stock_verify.py .
24 scenarios, 0 failures
$ nanoagent/.venv/bin/nanoagent plugin inspect .
exit 0
```

src/plugin/rules.py and verifier/rules.py are byte-identical. The scenario JSON was regenerated with
`tests/build_scenarios.py`.
