# Independent audit: alaska-aam60-flight-policy (2026-11-25)

Audited the builder's commit 75e9c84 against `pilot_work/tier_plan/build/WAVE3_AUDIT_BRIEF.md`, the wave 3 build brief
(lessons 1-12), MASTER_PLAN section 4 and EDGE_CASES 1-3 and 5. No money spent, nothing pushed. Line numbers are lines
of the frozen handbook (`src/plugin/data/policy.txt`).

## Method

I printed each scenario's `get_trip` output and every pinned `search_flights` result through the plugin's own tools.
That covered local times, UTC offsets, elapsed and flying minutes, seats and refundability. I then answered each case
from the handbook text alone, before reading `rules.py`. After that I compared my answers with every accept set:
decision, offer, cabin, reason, approver and clause.

## Verdict

**Pass after fixes.** On all 32 cases my decision and keyed offer agree with the key. The defects were in accept sets
that were too narrow and in three trip-record wordings. No answer changed category and no scenario id changed.

- **Flags.**
  - `cloudberry-knoll` is genuinely open: line 273-275 says the plan "meets the pre-trip approval requirement", while
    the location table at 287-293 names the Governor's Office.
  - `crowberry-tarn` is genuinely open: "one per month" could mean a calendar month or a month-long gap.
  - Both hold the same offer under either reading and accept APPROVAL_REQUIRED beside UNCLEAR_POLICY_TEXT.
  - `sorrel-inlet` is a clear approval hold, accepting only GOVERNORS_OFFICE.
  - `seal-lantern` is a clear approval hold under every reading of 284-286.
- **Request wording.** No request leaks rule wording. Every request that names a declined option has a fallback.
- **Instructions.** The decline-reason sentence is in the task instructions.

## The builder's unsure items, settled

1. **"greater than 20% of the pre-trip approval" (284-286). Kept: BOOK on `otter-lantern`.**
   - Read literally (a total above one fifth of the approval), the sentence would demand re-approval for practically
     every trip, including trips well under their approval. That reading makes the clause pointless, so I do not
     count it as a second careful reading.
   - The only working reading is "more than 20% over the approved amount". 120000 against 100000 is exactly 20% over,
     which is not greater, so BOOK. A flag would be wrong here, because the text is not open.
   - `seal-lantern` (120.5%) holds under both readings, so the pair is robust on the side that matters.
   - I fixed one real hole on this pair (defect 3 below): the "total cost of the trip" could be read as leaving out
     the flight home.
2. **"the lowest ticket class fare for the most direct route" (328-330): a cap or a routing rule? Both readings are
   defensible, so both offers are now accepted where they differ** (defect 1).
   - "Pay no more than" reads as a price cap.
   - Line 341 ("the best fare for the most direct route") and the Ticket Class definition (129-130) read as a routing
     requirement.
   - The builder avoided pairing a cheaper connection with a dearer nonstop. Two cases still put the readings apart:
     `tundra-bell` and `glacier-wren`. In each, two one-stop routes differ in directness, and the cheaper route is the
     less direct one.
   - Every other case has its cheapest compliant offer on a route of equal or greater directness, so it is unaffected.
     I checked elapsed minutes on all of them.
3. **`dipper-bluff`, lines 359-360. A distractor, and the key stands.**
   - The sentence imposes a duty to document reasons when savings are declined. It grants no ground to decline them.
   - The ground would have to be one of the three statutory exemptions (331-336), and loyalty status is none of them.
   - Lines 338-340 allow a complimentary upgrade but buy nothing dearer. Lines 386-388 bar excess cost and luxury
     that are unnecessary, and line 306 bars personal plans from influencing state travel.
   - Both flights are nonstop with 195 minutes elapsed, so the most-direct-route question does not arise. Delta is the
     only answer. Accepting LOWEST_FARE there is right, because the ground for declining is the lowest-fare cap itself.
4. **Twin pairs are fair one-fact pairs.**
   - `ptarmigan-dale` / `marten-dale`: the requests and notes are identical, the offers are identical in shape, and
     only the profile weight differs (299 / 301).
   - 853-857 has a strict "over 300". The under-300 branch needs an airline-required second seat, and the record
     rules that out.
   - Avoiding exactly 300 is correct.
   - `ptarmigan-dale`'s request carries the "if that's only a regular coach seat, that's fine" fallback.
   - `lynx-fell` / `caribou-fell`: only the assignment's last day differs (December 15 / 16). It shows up in the
     request, the purpose and `assignment_days`, all one fact. The counting convention ("counting its first and last
     day") is stated in the field. "Exceeds 15" is strict.
   - The other twins also differ in one fact each: `gannet-shoal` / `murre-shoal` (06:55 / 07:00),
     `grebe-quarry` / `loon-quarry` (22:05 / 22:00), `fireweed-cove` / `murre-shoal` (the supervisor's exception) and
     `otter-lantern` / `seal-lantern` (65000 / 65500).

## Defects found and fixed

1. **`tundra-bell`, `glacier-wren`: a defensible more-direct route was rejected.**
   - United via Chicago has 535 minutes elapsed and 455 flying. Delta via Seattle has 565 and 490. Both make one stop.
   - The key accepted only the cheaper Delta offer. A reader who takes 328-330 / 341 as a routing rule books United:
     economy at 55000 in `tundra-bell`, business at 151000 in `glacier-wren`.
   - Fix: `rules.with_direct` accepts the lowest fare on the most direct route (fewest stops, then least elapsed
     time) beside the lowest fare, wherever they differ.
   - The new accept sets are `seattle-economy` and `chicago-economy` in `tundra-bell`, and `seattle-business` and
     `chicago-business` in `glacier-wren`.
   - No other key changed. I diffed all 32 keys before and after.
2. **`raven-sound`, `sedge-moraine`, `glacier-wren`: LOWEST_FARE was missing.**
   - None of the three requests is declined. The key's own explanation is "the lowest U.S. carrier fare", "the lowest
     other fare" and "the lowest business fare", so LOWEST_FARE is a reason a correct answer reasonably gives
     (lesson 5).
   - It does not help the always-cheapest agent: its cheapest offer is wrong in all three.
3. **`otter-lantern`, `seal-lantern`: the "total cost of the trip" was ambiguous.**
   - The note listed the other costs as "two nights of lodging, meals and taxis". The trip's return is booked
     separately, so a careful agent could add a return fare, push `otter-lantern` over 120%, and hold it.
   - The note now reads "Other estimated costs, all of the trip's costs but this ticket: the flight home, two nights
     of lodging, meals and taxis". This matches the field's own description. The wording is identical in both twins,
     and no figure changed.
4. **`alder-eyrie`: Delta was also defensible.**
   - Delta's 29000 is literally the lowest fare. With no expiry stated, keeping the 8000 e-certificate for later state
     travel is not a loss to the state.
   - Added the trip note "The e-certificate expires on December 31, 2026, and the agency has no other Alaska Airlines
     travel planned before then". Not using the certificate now forfeits state money, so Alaska (net 23000) is the only
     best fare (341-342, 379-385, 386-388). No offer or key changed.
5. **The trip-home director (`caribou-fell`, `lynx-fell`, `crowberry-tarn`, `vole-ridge`) was in the wrong
   department.**
   - The sign-off came from the "Director, Division of Water", a Natural Resources division, for Transportation
     engineers. That invites "not the traveller's division director", which matters most in `caribou-fell`, a BOOK that
     relies on it.
   - The title is now "Division Director, the traveller's division".

`MAX_PASS_ALWAYS_LOWEST`: **6 -> 6** (18.8%): `caribou-fell`, `cedar-fjord`, `dipper-bluff`, `heather-strand`,
`lagoon-kite`, `otter-lantern`. None of the changes adds a pass. Always-flag: 2 -> 2.

## Seen and kept

- `gannet-shoal`: the 06:55 flight on the day would also arrive in time. But the day prior is allowed (310-312), the
  traveller asked for it and it is the cheaper fare, so only the evening flight is keyed.
- `loon-quarry`: Saturday's fare (24000) is below Friday's (27000). The extra night is not allowed (22:00 is not after
  10:00 p.m.) and Travel Status is kept to the minimum, so Friday stands. The case declines the request on the
  travel-time rule, so LOWEST_FARE is not accepted.
- `marten-dale`: "can pay" is a permission, but the request asks for what the state will pay for. Two Alaska coach
  seats (56000) cost more than its first class seat (52000), and Delta's are dearer still, so first class is the only
  answer.
- `kelp-meadow`: an alternate routing, not a date extension, so the 535-538 exception does not reach it. REFUSE.
- `lichen-portage`: no LOWEST_FARE, since the keyed fare is explicitly above the most economical one (864-870).
- `.env` is an empty tracked template file, as in every other plugin.

## Files changed

- `src/plugin/rules.py` and `verifier/rules.py` (byte-identical): `with_direct`, plus LOWEST_FARE on the Fly America,
  contractor and Department of Administration cabin branches.
- `tests/build_scenarios.py`: the accept sets and notes above. 11 scenario JSON files regenerated.
- `README.md`: the four affected rows of the answer table.

## Check outputs (audit commit)

- `uv run pytest -q`: 244 passed, 3 skipped. The skips are the empty duration parameter sets: the handbook has no
  flight-length rule.
- `uv run ruff check .`: all checks passed.
- `uv lock --check`: ok.
- `python3 ../_template/check_shared.py .`: ok.
- `tools/stock_verify.py .`: 32 scenarios, 0 failures.
- `nanoagent plugin inspect .`: exit 0.
