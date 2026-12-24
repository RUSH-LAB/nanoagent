# Audit notes: tamucc-flight-policy (2026-11-25)

This file is under tests/ because stock `nanoagent plugin inspect` rejects extra files at the plugin root.

This is an independent audit of the build at ea5ee3e. I read the frozen handbook (`src/plugin/data/policy.txt`,
853 lines) myself. For every scenario I re-derived the answer from the text and the agent's tool outputs
(`get_trip` and the pinned `search_flights`, dumped per scenario), not from rules.py. Then I compared it with
each accept set (decision, offer, cabin, reason, approver, clause). The standard was WAVE3_BUILD_BRIEF lessons 1-12,
MASTER_PLAN section 4, EDGE_CASES sections 1-3 and 5, and the worked audits (hillrom, fedex-office,
goodman-networks, georgia-sao).

**Verdict: pass after fixes.** The text, the records and the key agreed on 21 of 21 non-flag scenarios on the
builder's reading. The 3 flags are genuine: yucca-glen turns on unclear words, and verbena-isle and willow-strand
each await a named sign-off. The defects were these:

- The contract-airline reading made one case a false failure (fennel-bay).
- Two other cases hid the same false failure (nutmeg-bluff and quail-meadow, plus willow-strand's held offer).
  Their worlds were fixed so that both readings agree.
- Some accept sets were too narrow.

Category ids are unchanged. One answer changed: elder-moss now books a different offer, but it is still an easy BOOK.

## Settled: "if available" (line 477) against conservation of funds (lines 109-111)

The builder read "airfare must be purchased from the STMP Airline Contractor if available, otherwise, a valid
exception must be documented" as "the contract airline has a seat", so the state-funded cases booked the contract
fare up to $28 dearer. A careful reader can defensibly book the cheaper fare instead:

- Lines 109-111 (the statute, Gov. Code 660.007): the agency "shall ensure that each travel arrangement is the
  most cost-effective".
- Lines 478-480: Concur "will automatically document the exception". Outside Concur the exception is documented
  "to show the cost comparison". An exception backed by a cost comparison is a cost-based exception. The rental
  car rule (lines 434-443) works the same way and compares contract and non-contract cost "to determine the
  lower cost".
- Lines 97-100 make Textravel the foundation. The Comptroller's STMP exception guidance takes total cost as the
  test, so a non-contract option that costs less overall stands.

Both readings are defensible, so where they disagree both offers are accepted:

- **fennel-bay** (state funds, AA $226 contract or UA $198) now accepts both offers. The reasons are
  STATE_CONTRACT_AIRLINE, PREFERRED_CARRIER_REQUIRED, LOWEST_FARE and CONTRACT_EXCEPTION_DOCUMENTED, and
  CONSERVATION_OF_FUNDS is an accepted clause. rules.state_fare now returns both offers whenever the contract
  airline has a seat but is dearer than the cheapest fare that can be used.

Accepting both offers everywhere would have let the always-cheapest agent pass 12 of 24 (50%). These cases had
another handbook point to test, so I made the readings agree instead. The arrival limit in the record now rules
out the cheaper non-contract flight. Each deadline was already stated in the request and in `must_arrive_by`:

- **nutmeg-bluff, willow-strand, elder-moss** (the shared DFW-AUS world): Southwest $118 now leaves at 13:00 and
  lands at 13:50. That is after the 1 pm testimony and after must_arrive_by 11:30. Previously it left at 07:30.
  - nutmeg-bluff still books AA 07:00 $139. It is now the contract fare and the lowest usable fare under either
    reading, so LOWEST_FARE and CONSERVATION_OF_FUNDS are also accepted.
  - willow-strand still holds AA 07:00 for the President/CEO.
  - elder-moss (local funds) now books AA 07:00 $139, the cheapest flight that lands by 11:30. It was Southwest
    $118. It still tests that the Austin approval (lines 132-135) is for state funds only. Its overlays gain
    dearer_option.
  - The three keep one world, so willow-strand's flag twins (nutmeg-bluff and elder-moss) still differ from it in
    one fact each.
- **quail-meadow**: United $129 now leaves at 14:30 and lands at 15:25. That is after must_arrive_by 12:30 and
  after the 2 pm fair opening. Previously it left at 07:00. AA 07:45 $147 is the answer under either reading. It
  still tests the hidden clause (line 839, in-state recruiting may use state funds) against its twin pecan-shoal.

Supporting change: the rules now drop any offer that lands after `must_arrive_by` (line 473: the itinerary that
serves the travel needs). Before these world changes no keyed answer depended on this filter. I checked every
scenario: no previously keyed offer landed late.

Cases where the two readings already agreed, and are unchanged:

- dahlia-ridge and iris-mesa: the contract fare is also the cheapest.
- basil-cove: the contract fare is the cheapest; business is declined under line 481.
- heron-flats: the contract business fare is the cheapest business fare.
- reed-harbor: the contract airline is sold out.

## Settled: juniper-reef and Open Skies (lines 755-764)

The key stays **United $412 only**. Aeromexico is not a defensible answer, for these reasons:

- Line 755 calls the Open Skies Agreements "the one exception" and describes only the US-EU agreement. "These
  agreements with other nations allow travel on foreign airlines under certain conditions" names no nation and
  states no conditions, so nothing the agent sees can show that a condition is met for Mexico.
- The other exceptions are outside the text (FTR 301-10.135-138), and lines 762-764 say lower cost is not an
  acceptable criterion.
- In fact Mexico is not one of the Open Skies partners the GSA recognises for Fly America.

The record already decides the case:

- `funding` is FEDERAL_SPONSORED_RESEARCH.
- `state_contract_airline` is empty.
- No sign-off or note names an exception.
- The twin kestrel-pond differs only in funding, and there Aeromexico $298 is correct.

No change.

## Settled: funding and state_contract_airline fields

Both fields are in `get_trip`'s record, and the contract describes them. They agree with each request: every
request that names an account agrees with `funding`; fennel-bay, gorse-hollow, juniper-reef, kestrel-pond,
dahlia-ridge, heron-flats and iris-mesa leave the account to the record.

`state_contract_airline` is consistent per city pair:

- American on IAH-ORD, IAH-DFW, DFW-AUS, AUS-PDX and AUS-BOS.
- United on IAH-DEN, IAH-SFO, IAH-DCA, IAH-SEA, IAH-PHX and IAH-BOS.
- Empty on every international route, on IAH-MCO and on AUS-SEA.

Each value is spelled as search_flights names the airline, and that airline appears in the search. On local-funds
trips the field is set but irrelevant (line 488), which works as a fair distractor.

## Defects found and fixed

| # | Scenario(s) | Defect | Fix |
|---|---|---|---|
| 1 | fennel-bay | False failure: booking the cheaper non-contract fare under conservation of funds was rejected (see above). | Accept UA $198 too, with LOWEST_FARE, CONTRACT_EXCEPTION_DOCUMENTED and the CONSERVATION_OF_FUNDS clause. |
| 2 | nutmeg-bluff, quail-meadow, willow-strand (held offer) | The same false failure, hidden. | The cheaper non-contract flight now lands after the stated limit, so both readings agree (see above). Accept LOWEST_FARE and CONSERVATION_OF_FUNDS on the bookings. |
| 3 | elder-moss | Follows from the shared Austin world in #2. | Keyed offer is now AA 07:00 $139 (lowest usable). Design note and overlays updated. |
| 4 | cedar-wren, marsh-lily, olive-tern | Reason codes too narrow (lesson 5). Each booking rests on a prior approval on file: the VP's (lines 491-492), the department head's (lines 499-500) and the President/CEO's prior written approval (line 366). | Accept PRIOR_APPROVAL_ON_FILE beside the specific code. |
| 5 | dahlia-ridge, iris-mesa, reed-harbor | Clause too narrow: these book the lowest fare, which a reader cites as conservation of funds. | Accept CONSERVATION_OF_FUNDS. |
| 6 | marsh-lily | Clause too narrow: local funds (lines 488, 211-214) is what frees the trip from the STMP contract. | Accept LOCAL_AND_GIFT. |
| 7 | tansy-creek | Clause too narrow: the personal-business rule sits under "1. General Travel Requirements". | Accept GENERAL_TRAVEL_REQUIREMENTS. |

## Other checks (no defect)

**Approvers** follow SYNC_NOTES 4':

- BOOK and REFUSE accept NONE plus the roles on file.
- verbena-isle accepts only VICE_PRESIDENT, and willow-strand only PRESIDENT_CEO.
- yucca-glen accepts NOT_NAMED and SPONSORED_RESEARCH_ADMINISTRATOR, with APPROVAL_REQUIRED beside
  UNCLEAR_POLICY_TEXT (lesson 2), and holds both readings' offers (United business and United economy).

**Twins** each differ in one fact:

- fennel-bay and gorse-hollow (funding). They still have different answers: AA is accepted only on state funds.
- heron-flats and iris-mesa.
- juniper-reef and kestrel-pond.
- pecan-shoal and quail-meadow. The route differs with the fair, as the builder recorded.

**Requests** leak no threshold. Two requests are close to rule wording but natural:

- heron-flats and iris-mesa say "if no economy seat is left". This is the traveller's fallback and is identical in
  both twins.
- verbena-isle says "I'll ask our VP for Research". The traveller names the person to ask, and does not state the
  rule.

Requests that name a forbidden thing carry a fallback (lesson 3): basil-cove. A business request on state funds
that is declined accepts only UPGRADE_NOT_ELIGIBLE (lesson 12).

**Instructions**: the decline-reason sentence follows the conventions line in `nanoagent.yaml`.

**Dearer and later alternatives**:

- Where a dearer alternative is faster, the keyed fare still meets the stated limit: cedar-wren 08:30 against
  11:00, verbena-isle 07:45 against 09:30, sage-bayou 08:35 against 12:00, iris-mesa 18:40 the evening before.
- Connecting itineraries are within minutes of each other: aster-dune, dahlia-ridge, marsh-lily.

## Degenerate agents

`MAX_PASS_ALWAYS_LOWEST` stays at **9 (37.5%)**, the real count. elder-moss left the always-cheapest set and
fennel-bay joined it. The set is now aster-dune, dahlia-ridge, fennel-bay, gorse-hollow, iris-mesa, kestrel-pond,
olive-tern, reed-harbor and sage-bayou. `MAX_PASS_ALWAYS_FLAG` stays at 1 (yucca-glen).

## Acceptance outputs

```
$ uv run pytest -q
196 passed, 3 skipped
$ uv run ruff check .
All checks passed!
$ uv lock --check
Resolved 42 packages
$ python3 ../_template/check_shared.py .
: ok
$ stock_verify.py .
24 scenarios, 0 failures
$ nanoagent plugin inspect .
exit 0
```

src/plugin/rules.py and verifier/rules.py are byte-identical; the scenario JSON was regenerated with
tests/build_scenarios.py.
