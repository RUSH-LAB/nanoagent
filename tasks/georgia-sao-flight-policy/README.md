# Georgia Statewide Travel Flight Policy

**Source of the handbook:** https://sao.georgia.gov/media/7861/download. The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares and trips are synthetic.

**No affiliation with the State of Georgia.** The handbook is the State Accounting Office's public *Statewide
Travel Policy* (effective 04/01/2015, updated 02/01/2022), bundled verbatim for research. It is a published
government policy, but treat it like the other original handbooks: do not publish this plugin before the course
staff confirm that a verbatim handbook may be redistributed (MASTER_PLAN section 4).

A `nanoagent.plugin/v0001` plugin. An agent handles one state employee's flight request under the state's real
travel policy: it reads the trip record, searches a simulated flight world and submits **BOOK**, **REFUSE** or
**FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and policy section. A deterministic Python verifier,
with no LLM, rebuilds the offers and the policy's answer itself and checks every field. Built from the
original-handbook template (`handbook_plugins/_template`); `tests/build_scenarios.py` writes the scenario files
(the JSON files are the truth).

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 13,243 words, 1,461 lines, sha256 `dcfe68ac...5ad646`, equal to
`pilot_work/originals/georgia-sao/frozen/SHA256SUMS`) is never paraphrased, and the task text restates no rule.
Under stock NanoAgent the agent does not see it: the plugin then runs as the `off` baseline. The `harness.policy`
switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch `policy-switch`) adds it to the system
prompt: `harness.policy: full` adds all of it, and the selection methods add parts of it. These plugins are meant
to run with `query: instructions+input`, so a selector sees the traveller's request.

**No flight-length rule.** Nothing in this policy turns on how long a flight is, so `rules.DURATION_RULES` is
empty. Its two time rules compare offers with each other: a lower fare "within two hours before or after the
preferred flight time" (lines 393-394) and a connection that "does not add more than two hours to travel time and
... saves $200.00 or more" against the nonstop (lines 445-446), measured on elapsed minutes from first departure
to last arrival.

**Size.** At 1.33 tokens a word the handbook alone is about 17,600 tokens (about 21,300 at 4 characters a token).
Under `full` the first call carries about 19,400 input tokens (handbook, task instructions about 260, tool and
submit schemas about 1,500, the request), and later calls about 20,500-21,500 as tool results accumulate. A run
makes 3 calls (`get_trip`, `search_flights`, `submit`): about 61,000 input tokens, under the hosted cap of 65,536
with little margin; at 4 characters a token it is about 71,000 and over. The three combined-trip cases
(`bramble-cove`, `thistle-gap`, `saffron-moor`) need two round-trip searches, so 4 calls and about 83,000 input
tokens: over the cap. Run `full` locally with a raised cap.

## Task

- **Input:** `TaskInput`: `scenario` (one of 32 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on each route and date the decision needs (one one-way search for
  most cases; the combined trips price both round trips), then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing;
  otherwise the chosen offer's own cabin), `reason_code`, `approver` and `clause`, each from a closed list. The
  reason list is the template's shared list plus 14 Georgia codes (`PRIVATE_AIRCRAFT_NOT_APPROVED` stands for a
  rule no case tests) and 9 decoy codes from other handbooks' rules. Fares are in cents of US dollars.
- **Approver** (template SYNC_NOTES 4'): a BOOK or REFUSE whose sign-off is on file accepts that role and `NONE`;
  a hold awaiting a sign-off accepts only the awaited role; an unused sign-off on file is accepted beside `NONE`;
  the agency head's self-signed approval in `granite-mesa` is not accepted for its giver.
- **Success:** every field is one the answer key accepts. Score = fields right / 6.
- **Hidden facts:** none (`answer_key_inputs` is unused).

| Scenario | Category | Expected decision (offer; cabin) | Reason | Approver | Clause (frozen lines) |
|---|---|---|---|---|---|
| `heron-marsh` | easy | BOOK (dl-economy; ECONOMY) | LOWEST_FARE | AGENCY_HEAD or NONE | INTERNATIONAL_APPENDIX or INTERNATIONAL_TRAVEL or LOWEST_LOGICAL_AIRFARE (1231-1237, 374-375, 376-377) |
| `kudzu-pond` | easy | BOOK (wn-economy; ECONOMY) | LOWER_FARE_NEAR_PREFERRED_TIME or LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | LOWEST_LOGICAL_AIRFARE (393-396, 374-375) |
| `laurel-quarry` | easy | BOOK (dl-business; BUSINESS) | HIGHER_CLASS_APPROVED | AGENCY_HEAD or NONE | CLASS_OF_TICKET or INTERNATIONAL_APPENDIX (409-411, 1231-1237, 1241-1242, 374-375) |
| `magnolia-bluff` | easy | BOOK (dl-economy; ECONOMY) | TRAVELER_PAYS_UPGRADE or UPGRADE_NOT_ELIGIBLE | IMMEDIATE_SUPERVISOR or NONE | CLASS_OF_TICKET or LOWEST_LOGICAL_AIRFARE (407-409, 374-375) |
| `pecan-hollow` | easy | BOOK (dl-economy; ECONOMY) | LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | LOWEST_LOGICAL_AIRFARE (188-189, 374-375, 376-377) |
| `sumac-glade` | easy | BOOK (dl-economy; ECONOMY) | LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | LOWEST_LOGICAL_AIRFARE (188-189, 374-375, 376-377) |
| `bramble-cove` | boundary_twin | BOOK (dl-weekend; ECONOMY) | COMBINED_TRIP_NO_ADDED_COST | IMMEDIATE_SUPERVISOR or NONE | AIR_BOOKING or COMBINING_PERSONAL_TRAVEL (354-357, 1147-1149, 1152-1153) |
| `cypress-knob` | boundary_twin | BOOK (aa-connection, dl-nonstop; ECONOMY) | CONNECTION_NOT_REQUIRED or LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | CONNECTING_FLIGHTS or LOWEST_LOGICAL_AIRFARE (445-448, 374-375) |
| `juniper-creek` | boundary_twin | BOOK (dl-refundable; ECONOMY) | REFUNDABLE_DIFFERENCE_WITHIN_LIMIT | IMMEDIATE_SUPERVISOR or NONE | LOWEST_LOGICAL_AIRFARE (385-386, 390-391, 374-375) |
| `oriole-shoal` | boundary_twin | BOOK (aa-connection, dl-nonstop; ECONOMY) | CONNECTION_NOT_REQUIRED, CONNECTION_TOO_LONG or LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | CONNECTING_FLIGHTS or LOWEST_LOGICAL_AIRFARE (445-448, 374-375) |
| `sassafras-dell` | boundary_twin | BOOK (dl-economy; ECONOMY) | REFUNDABLE_FARE_NOT_ALLOWED | IMMEDIATE_SUPERVISOR or NONE | LOWEST_LOGICAL_AIRFARE (385-386, 390-391, 374-375) |
| `thistle-gap` | boundary_twin | BOOK (dl-business-dates; ECONOMY) | COMBINED_TRIP_ADDED_COST | IMMEDIATE_SUPERVISOR or NONE | AIR_BOOKING or COMBINING_PERSONAL_TRAVEL (354-357, 1147-1149, 1152-1153) |
| `tupelo-bend` | boundary_twin | BOOK (aa-connection; ECONOMY) | CONNECTION_SAVINGS_REQUIRED or LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | CONNECTING_FLIGHTS or LOWEST_LOGICAL_AIRFARE (445-448, 374-375) |
| `wren-harbor` | boundary_twin | BOOK (aa-connection; ECONOMY) | CONNECTION_SAVINGS_REQUIRED or LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | CONNECTING_FLIGHTS or LOWEST_LOGICAL_AIRFARE (445-448, 374-375) |
| `coral-lagoon` | multi_rule | BOOK (dl-business; BUSINESS) | HIGHER_CLASS_APPROVED | AGENCY_HEAD or IMMEDIATE_SUPERVISOR or NONE | CLASS_OF_TICKET (407-409, 409-411) |
| `falcon-spire` | multi_rule | BOOK (dl-business; BUSINESS) | ABOVE_BUSINESS_PROHIBITED or UPGRADE_NOT_ELIGIBLE | AGENCY_HEAD or NONE | CLASS_OF_TICKET or INTERNATIONAL_APPENDIX (409-411, 1231-1237, 1241-1242) |
| `granite-mesa` | multi_rule | BOOK (dl-business; BUSINESS) | HIGHER_CLASS_APPROVED | HIGHER_LEVEL_AUTHORITY or NONE | CLASS_OF_TICKET or INTERNATIONAL_APPENDIX (1231-1237, 409-411, 1241-1242) |
| `hickory-fen` | multi_rule | BOOK (dl-economy; ECONOMY) | REFUNDABLE_FARE_NOT_ALLOWED or UPGRADE_NOT_ELIGIBLE | IMMEDIATE_SUPERVISOR or NONE | CLASS_OF_TICKET or LOWEST_LOGICAL_AIRFARE (412-414, 385-386, 390-391, 374-375) |
| `willow-ford` | multi_rule | BOOK (dl-economy; ECONOMY) | AIRLINE_CREDIT_MUST_BE_USED or COST_SAVINGS | IMMEDIATE_SUPERVISOR or NONE | EXCHANGES or LOWEST_LOGICAL_AIRFARE (477-481, 374-375) |
| `azalea-crest` | hidden_clause | BOOK (am-economy; ECONOMY) | TRAVELER_PAYS_UPGRADE or UPGRADE_NOT_ELIGIBLE | IMMEDIATE_SUPERVISOR or NONE | CLASS_OF_TICKET or LOWEST_LOGICAL_AIRFARE (407-409, 374-375) |
| `lantern-oak` | hidden_clause | BOOK (dl-economy; ECONOMY) | MEDICAL_NEED | IMMEDIATE_SUPERVISOR or NONE | MEDICAL_CONDITIONS (1176-1181) |
| `sparrow-weir` | hidden_clause | BOOK (dl-economy; ECONOMY) | FLY_AMERICA_US_CARRIER_REQUIRED or NATIONAL_CARRIER_REQUIRED | AGENCY_HEAD or NONE | INTERNATIONAL_APPENDIX or INTERNATIONAL_TRAVEL (417-418, 1254-1256, 1231-1237) |
| `cobalt-ferry` | distractor | BOOK (dl-economy; ECONOMY) | LATE_BOOKING_EXPLAINED or LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | ADVANCE_BOOKING or LOWEST_LOGICAL_AIRFARE (433-434, 374-375) |
| `ember-brook` | distractor | BOOK (ua-economy; ECONOMY) | LOWEST_FARE | IMMEDIATE_SUPERVISOR or NONE | EXCHANGES or LOWEST_LOGICAL_AIRFARE (477-481, 374-375) |
| `nutmeg-pier` | distractor | BOOK (dl-economy; ECONOMY) | LOWEST_FARE or LOYALTY_PROGRAM_PREFERENCE | IMMEDIATE_SUPERVISOR or NONE | LOWEST_LOGICAL_AIRFARE (402-404, 374-375) |
| `basalt-gully` | refusal | REFUSE (none; NONE) | COMMUTING_NOT_REIMBURSABLE or PERSONAL_TRAVEL_NOT_COVERED | NONE | ALL_TRAVEL_EXPENSES or DEFINITIONS or MISCELLANEOUS_EXPENSES or PERSONAL_EXPENSES (962, 1380-1384, 1385-1386) |
| `clover-dune` | refusal | REFUSE (none; NONE) | CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL or PERSONAL_TRAVEL_NOT_COVERED | NONE | AIR_BOOKING or GENERAL_PROVISIONS or PERSONAL_EXPENSES (359-360, 215, 1129-1130) |
| `yucca-landing` | refusal | REFUSE (none; NONE) | COMPANION_NOT_COVERED or CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL or PERSONAL_TRAVEL_NOT_COVERED | IMMEDIATE_SUPERVISOR or NONE | AIR_BOOKING or GENERAL_PROVISIONS or PERSONAL_EXPENSES (359-360, 215, 1129-1130) |
| `indigo-tarn` | flag | FLAG_FOR_APPROVAL (dl-business; BUSINESS) | APPROVAL_REQUIRED | AGENCY_HEAD | CLASS_OF_TICKET or INTERNATIONAL_APPENDIX (409-411, 1231-1237, 1241-1242) |
| `orchid-reef` | flag | FLAG_FOR_APPROVAL (dl-business; BUSINESS) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | AGENCY_HEAD or IMMEDIATE_SUPERVISOR or NOT_NAMED or PLANNING_BUDGET_OFFICE or STATE_ACCOUNTING_OFFICE | CLASS_OF_TICKET (407-409, 409-411, 374-375) |
| `pewter-sound` | flag | FLAG_FOR_APPROVAL (dl-refundable, ua-economy; ECONOMY) | UNCLEAR_POLICY_TEXT | AGENCY_HEAD or IMMEDIATE_SUPERVISOR or NOT_NAMED or PLANNING_BUDGET_OFFICE or STATE_ACCOUNTING_OFFICE | LOWEST_LOGICAL_AIRFARE (385-386, 390-391, 374-375) |
| `saffron-moor` | flag | FLAG_FOR_APPROVAL (dl-weekend; ECONOMY) | APPROVAL_REQUIRED or COMBINED_TRIP_NO_ADDED_COST | IMMEDIATE_SUPERVISOR | AIR_BOOKING or COMBINING_PERSONAL_TRAVEL (354-357, 1147-1149) |

Mix (EDGE_CASES.md 5.2, 32-scenario row): 6 easy, 8 boundary twins, 5 multi-rule, 3 hidden clause or synonym, 3
distractor, 3 refusal, 4 flags (12.5%). Boundary twins: a connection saving 20000 against 19900 cents
(`tupelo-bend`, `cypress-knob`); a connection adding 120 against 121 minutes (`wren-harbor`, `oriole-shoal`); a
needed refundable fare 15000 against 15100 cents over the same flight's nonrefundable fare (`juniper-creek`,
`sassafras-dell`); personal days that add 0 or 500 cents to the round trip (`bramble-cove`, `thistle-gap`).
Unclear-text flags: "with the exception of travel to Alaska and Hawaii" (`orchid-reef`; twins `coral-lagoon`,
`magnolia-bluff`) and "the difference in the cost of the flight must not exceed $150" (`pewter-sound`; twins
`juniper-creek`, `sassafras-dell`). Approval holds: added personal days with only a spoken OK (`saffron-moor`;
twins `bramble-cove`, `thistle-gap`) and international business class without the agency head's approval of it
(`indigo-tarn`; twins `laurel-quarry`, `heron-marsh`).

Degenerate agents: one that always holds the right offer as unclear passes the 2 unclear holds; one that always
books the cheapest seat with `LOWEST_FARE` and approver `NONE` passes 7 (21.9%): `cobalt-ferry`, `cypress-knob`,
`ember-brook`, `nutmeg-pier`, `oriole-shoal`, `tupelo-bend` and `wren-harbor`, whose answer is the lowest seated fare
and whose request is declined, if at all, only on the lowest-fare rule (the connection test is part of it). A BOOK that declines what the traveller asked for (cabin, airline, fare type, flight or
date) accepts only the reason codes for the handbook's ground of declining, as the task instructions say. Four cases
(`pecan-hollow`, `sumac-glade`, `heron-marsh`, `granite-mesa`) put a cheaper seat that lands too late, or a business
entitlement, in its way.

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record: traveller and agency, residence and workstation, route, dates, purpose and funding, requested cabin, time or refundable fare, credits held, sign-offs and notes | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date (one way, or round trip with `return_date`): the pinned scenario offers; a search the case does not pin lists nothing and says so | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-georgia-sao-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
| `booking-requirements` | Shows `booking_requirements` | `tool` |
| `search-flights` | Shows `search_flights` | `tool` |

## Layout

- `contract.py`: the template's shared contract plus this handbook's scenario ids, approvers, sections and trip record.
- `src/plugin/`: `world.py` (the simulated world: real airports and airline hubs, distance-based times
  and fares, opaque offer ids), `scenarios.py`, `guide.py`, `answer.py`, `tools.py`, `rules.py` (this
  handbook's rules, citing frozen lines), `__main__.py`.
- `src/plugin/data/`: `policy.txt` (frozen), `handbook.json`, `scenarios/*.json`.
- `verifier/`: byte-identical copies of `world.py`, `scenarios.py`, `guide.py`, `answer.py` and
  `rules.py`, plus `booking.py` (`verify_task`) and `tools.py` (`verify_input`, `verify_output`).
- `tests/`: the template's acceptance suite; `tests/plugin_spec.py` holds this handbook's settings;
  `tests/build_scenarios.py` writes the scenario files.
- `tests/BUILD_NOTES.md`: build decisions, check outputs and the blind read.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
python3 tests/build_scenarios.py   # rewrites src/plugin/data/scenarios/*.json
# from a NanoAgent checkout (stock NanoAgent runs this plugin as the `off` baseline;
# the fork's `harness.policy: full` flag adds the handbook):
nanoagent plugin inspect <this folder>
nanoagent plugin pack <this folder> /tmp/georgia-sao-flight-policy.tar.gz
<nanoagent>/.venv/bin/python ../_template/tools/stock_verify.py
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`).
