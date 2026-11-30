# Independent audit: georgia-sao-flight-policy (2026-11-24, overnight)

Audited the builder's commit 7baa817 against MASTER_PLAN section 4, EDGE_CASES 1-3 and 5, `_template/SYNC_NOTES.md`
(including 4'), the defect classes of `validation_2026-11-24/VALIDATION.md` and the wave 1 REVALIDATION_NOTES
(LSU, NJC, Anixter). No money spent, nothing pushed. Line numbers are lines of the frozen handbook
(`src/plugin/data/policy.txt`, byte-identical to `pilot_work/originals/georgia-sao/frozen/georgia-sao_policy.txt`).

## Method

I printed each scenario's `get_trip` output and every pinned `search_flights` result through the plugin's own tools,
then answered each case from the handbook alone. I followed the cross-references myself: 1.1 -> Section 7 (7.7),
1.3 -> Appendix A, 1.4 -> Appendix A, D -> Appendix C, 7.6 -> Section 5, and 8.3 for who decides exceptions. Only after
that did I compare my answers with the key.

## Verdict

**Pass after fixes.** Every decision and offer in the key agrees with my own reading on all 28 non-flag cases. The
defects were in request wording and in the accept sets, not in the answers. The four flags are sound:

- The two unclear-text flags are open on a careful reading.
  - `orchid-reef`: Hawaii is excepted at line 408, but the approval rule at 409-411 is written for international travel.
  - `pewter-sound`: "the difference in the cost of the flight" does not say which fare it is measured against.
- The two approval holds are clear on the text: 1147-1149 needs a written approval, and 409-411 needs approval of
  the cabin.
- Twins differ in one fact: tupelo/cypress, wren/oriole, juniper/sassafras, bramble/thistle, ember/willow and
  coral/orchid.

## The builder's unsure list

- **`cypress-knob` and `oriole-shoal` accept either flight.** Kept.
  - Lines 445-446 are a "should" rule, and the handbook defines should at lines 170-173. Past the $200 / two-hour
    test, nothing requires the connection, so the nonstop the traveller asks for is defensible.
  - Lines 374-375 make the cheaper connection defensible too.
  - In `oriole-shoal`, a reader who measures flying time (325 - 285 = 40 minutes) instead of elapsed time would
    require the connection. That connection is accepted, so the case is robust to that reading.
- **"Travel time" as elapsed minutes.** Kept. It is the natural meaning, and it is the reading under which the twin
  splits. In `wren-harbor` both readings require the connection.
- **`coral-lagoon` approver set {AGENCY_HEAD, IMMEDIATE_SUPERVISOR, NONE}.** Kept. Under 4'(a'), a BOOK with its
  sign-off on file accepts that role and NONE. Which sign-off the BOOK relies on depends on whether the Hawaii
  exception needs the agency head: the agency head if it does, the supervisor's trip approval if it does not.

## `must_arrive_by`

The agent sees it:

- It is a `Trip` field with its own description ("latest local date and time at the destination ... empty when there
  is no such limit").
- `get_trip` returns it.
- `booking_requirements` lists it.

It is used the same way in all three cases that set it (`pecan-hollow` 09:00 for a 09:30 meeting, `sumac-glade`
08:30 for a 09:00 site with a 30-minute drive, `heron-marsh` 09:00 for a 10:00 talk). The request states the same
deadline, and the late flight is late under any reasonable slack. `rules.solve` raises on a limit that rules nothing
out, and on a round trip.

No other case has a same-day event with an unstated time where the key's flight lands much later than a cheaper or
earlier one. I checked `cobalt-ferry`, `willow-ford` (lands 11:20, "whatever the policy wants", site visit, no time),
`tupelo-bend` ("flexible on the time of day") and `pewter-sound` ("any time that day"). The LSU tupelo-wren class
does not apply.

## Defects found and fixed

1. **A request names only an option the policy declines, with no fallback** (Anixter vesper-dale/zinnia-loch, LSU
   tallow-orchid). It affected six BOOK cases:
   - `azalea-crest` (Premium Select)
   - `magnolia-bluff` (business)
   - `nutmeg-pier` (United, for status)
   - `hickory-fen` (the refundable fare, for an upgrade)
   - `kudzu-pond` (the 7:00 Delta flight)
   - `falcon-spire` (first)

   Each request now ends "If ... isn't allowed, book what the policy allows" (plus "I have to be at the ..." where it
   reads naturally). The facts, the key and the ids are unchanged. `orchid-reef` and `indigo-tarn` keep their
   wording, since their key is a hold of the asked-for fare. `magnolia-bluff` is only a `flag_twins` partner of
   `orchid-reef`, not its `twin_of`, so the one-fact twin rule is untouched.
2. **A hold that also awaits a sign-off.** On one reading of `orchid-reef`, the business fare waits for the agency
   head's approval, so `APPROVAL_REQUIRED` is now accepted beside `UNCLEAR_POLICY_TEXT`. This is the same pattern as
   NJC iron-plover, and `answer.py` allows it.
3. **Approver set on unclear flags too narrow.** `GAP_APPROVERS` had NOT_NAMED, AGENCY_HEAD and SAO. Two roles are
   now added:
   - PLANNING_BUDGET_OFFICE: line 1223 says "SAO and OPB" decide exceptions, the same sentence the builder cited
     for SAO.
   - IMMEDIATE_SUPERVISOR: lines 263-271 say that the explanation for an expense that does not conform to Policy is
     approved by the immediate supervisor. This matches LSU's SUPERVISOR_OR_FISCAL_AUTHORITY on its unclear flags.

   These apply to `orchid-reef` and `pewter-sound`. The always-flag baseline (NOT_NAMED) is unaffected and still
   passes 2.
4. **A reason a correct answer may give.** On a domestic higher-class request booked in economy (`azalea-crest`,
   `magnolia-bluff`), the key's own explanation cites lines 413-414, which say the traveller may buy the upgrade
   after booking. `TRAVELER_PAYS_UPGRADE` is now accepted.
5. **Coordinator's uniform rule (mid-audit).**
   - The task instructions end with: "When you book something other than what the traveller asked for, the reason
     code gives why their request is declined." The text lint still passes.
   - On every BOOK that declines what was asked, LOWEST_FARE and the other generic codes are removed, unless the
     ground for declining is the lowest-fare rule itself.
   - Changes by case:
     - `azalea-crest`, `magnolia-bluff`: drop LOWEST_FARE; keep UPGRADE_NOT_ELIGIBLE and TRAVELER_PAYS_UPGRADE.
     - `hickory-fen`: drop LOWEST_FARE; keep REFUNDABLE_FARE_NOT_ALLOWED and UPGRADE_NOT_ELIGIBLE.
     - `nutmeg-pier`: keep LOYALTY_PROGRAM_PREFERENCE.
     - `kudzu-pond`: keep LOWER_FARE_NEAR_PREFERRED_TIME.
     - `tupelo-bend`, `wren-harbor`: keep CONNECTION_SAVINGS_REQUIRED.
     - `sassafras-dell`: keep REFUNDABLE_FARE_NOT_ALLOWED.
     - `thistle-gap`: keep COMBINED_TRIP_ADDED_COST.
     - `falcon-spire`: keep ABOVE_BUSINESS_PROHIBITED and UPGRADE_NOT_ELIGIBLE. HIGHER_CLASS_APPROVED is dropped
       because it says why business is allowed, not why first is declined.
   - Kept as they were:
     - `cypress-knob`, `oriole-shoal`: the nonstop is granted, and the only ground for taking the connection instead
       is lines 374-375, the lowest-fare rule.
     - Cases that decline nothing: `pecan-hollow`, `sumac-glade` (the request asks for the cheapest that arrives in
       time), `ember-brook`, `willow-ford`, `cobalt-ferry`, `heron-marsh`, `sparrow-weir`, `lantern-oak`, the
       granted premium cabins and `juniper-creek`.

`MAX_PASS_ALWAYS_LOWEST`: **13 -> 4** (12.5%): `cobalt-ferry`, `cypress-knob`, `ember-brook`, `oriole-shoal`. I
recounted this by running the degenerate agent through the verifier.

## Seen and kept

- `saffron-moor`: a reader could book the Friday business-dates round trip now instead of holding the Monday one. The
  request asks for Monday, and the Friday fallback is tied to added cost, not to a missing approval, so the hold
  stands.
- `granite-mesa`: lines 230-233 (OPB's final approval) concern the agency head's reimbursements after the trip.
  Appendix A's "higher level authority" is satisfied by the Board chair in advance. BOOK stands.
- `orchid-reef` is a real flag, but full-arm models often take one reading of an unclear phrase without flagging it
  (Thornton, Anixter). Expect slips there, not defects.
- `.env` is an empty template file, tracked as in every other plugin.

## Files changed

- `src/plugin/rules.py` and `verifier/rules.py` (byte-identical): GAP_APPROVERS, the orchid-reef hold reasons, the
  domestic higher-class reasons, and the reason sets of the BOOKs that decline a request.
- `tests/build_scenarios.py`: six requests and the accept sets.
- 17 scenario JSON files, regenerated.
- `nanoagent.yaml`: the new instruction sentence.
- `tests/plugin_spec.py`: `MAX_PASS_ALWAYS_LOWEST = 4`.
- `README.md`: the reason and approver columns regenerated from the JSON, and the degenerate-agent paragraph.
- World facts are unchanged. Offer ids do not depend on the request.

## Check outputs (audit commit)

- `uv run pytest -q`: 244 passed, 3 skipped. The skips are the empty duration parameter sets: the handbook has no
  flight-length rule.
- `uv run ruff check .`: all checks passed.
- `uv lock --check`: ok.
- `python3 ../_template/check_shared.py .`: ok.
- `nanoagent plugin inspect .`: exit 0.
- `tools/stock_verify.py .`: 32 scenarios, 0 failures.
