# State of Alaska AAM 60 Travel Flight Policy

**Source of the handbook:** https://doa.alaska.gov/dof/manuals/aam/resource/60t.pdf. The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares and trips are synthetic.

**No affiliation with the State of Alaska.** The handbook is the Department of Administration's public *Alaska
Administrative Manual (AAM) 60, Travel* (sections dated 2005 to 07/26), bundled verbatim for research. It is a
published government manual, but treat it like the other original handbooks: do not publish this plugin before the
course staff confirm that a verbatim handbook may be redistributed (MASTER_PLAN section 4).

A `nanoagent.plugin/v0001` plugin. An agent handles one Anchorage-based traveller's flight request under the state's
real travel manual: it reads the trip record, searches a simulated flight world and submits **BOOK**, **REFUSE** or
**FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and manual section. A deterministic Python verifier,
with no LLM, rebuilds the offers and the manual's answer itself and checks every field. Built from the
original-handbook template (`handbook_plugins/_template`); `tests/build_scenarios.py` writes the scenario files
(the JSON files are the truth).

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 10,574 words, 1,190 lines, sha256 `fc061bd4...d4a5`, equal to
`pilot_work/originals/alaska-aam60/frozen/SHA256SUMS`) is never paraphrased, and the task text restates no rule.
Under stock NanoAgent the agent does not see it: the plugin then runs as the `off` baseline. The `harness.policy`
switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch `policy-switch`) adds it to the system
prompt: `harness.policy: full` adds all of it, and the selection methods add parts of it. These plugins are meant
to run with `query: instructions+input`, so a selector sees the traveller's request.

**No flight-length rule.** Nothing in AAM 60 turns on how long a flight is, so `rules.DURATION_RULES` is empty. Its
clock and number rules are coded in `rules.py`: the day before only when the only flights that serve the business
"depart prior to 7:00 a.m." and an extra night only when they "arrive after 10:00 p.m." (lines 310-313, local
time), "weighing over 300 pounds" (853-855), a travel period that "exceeds 15 consecutive days" (316-317) and a trip
total "greater than 20%" over the pre-trip approval (284-286), all strict.

**Only Anchorage.** The shared world has one Alaska airport (ANC); Juneau and Fairbanks are missing, so every case
is a trip between Anchorage and outside Alaska and the in-state approval tier (lines 288-289) has no case
(`tests/BUILD_NOTES.md`, template change requests).

**Size.** At 1.33 tokens a word the handbook alone is about 14,100 tokens (about 17,100 at 4 characters a token).
Under `full` the first call carries about 15,900 input tokens (handbook, task instructions about 270, tool and
submit schemas about 1,500, the request), and later calls about 17,000-18,000 as tool results accumulate. A run
makes 3 calls (`get_trip`, `search_flights`, `submit`): about 51,000 input tokens, under the hosted cap of 65,536
(about 60,000 at 4 characters a token). The five cases with two pinned searches (`gannet-shoal`, `murre-shoal`,
`fireweed-cove`, `loon-quarry`, `grebe-quarry`) need 4 calls, about 70,000 input tokens: over the cap. Run `full`
locally with a raised cap.

## Task

- **Input:** `TaskInput`: `scenario` (one of 32 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on each route and date the decision needs, then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing),
  `reason_code`, `approver` and `clause`, each from a closed list. The reason list is shared by every handbook plugin
  and holds codes for rules this handbook lacks, plus decoy codes from other handbooks' rules. The approver is the
  role whose sign-off the decision relies on, on file or awaited; a BOOK or REFUSE with its sign-offs on file accepts
  those roles and `NONE` (template SYNC_NOTES 4'); a hold accepts only the awaited roles; a sign-off its giver had
  no power to give (the division director's trip home in `lynx-fell` and `vole-ridge`) is not accepted.
- **Success:** every field is one the answer key accepts. Score = fields right / 6.

| Scenario | Category | Expected decision (offer) | Reason | Approver | Clause cited (frozen lines) |
|---|---|---|---|---|---|
| `aspen-quill` | easy | BOOK (morning-refundable; ECONOMY) | LOWEST_FARE or REFUNDABLE_TICKET_AGENCY_DECISION | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (345-346, 341-344) |
| `cedar-fjord` | easy | BOOK (canada-economy; ECONOMY) | LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (328-330, 341-344, 287-293) |
| `lagoon-kite` | easy | BOOK (nonstop-economy; ECONOMY) | LOWEST_FARE or PRIOR_APPROVAL_ON_FILE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PRE_TRIP_APPROVALS or PURCHASE_POLICIES or TICKET_CLASS_DEFINITION or TRAVEL_APPROVALS (273-275, 287-293, 328-330) |
| `spruce-harbor` | easy | BOOK (early-economy; ECONOMY) | LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (129-130, 328-330, 341-344, 287-293) |
| `tundra-bell` | easy | BOOK (seattle-economy or chicago-economy; ECONOMY) | COMPLIMENTARY_UPGRADE_ONLY or LOWEST_CLASS_REQUIRED or UPGRADE_NOT_ELIGIBLE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (129-130, 328-330, 331-336, 338-340) |
| `willow-crane` | easy | BOOK (alaska-economy; ECONOMY) | LOWEST_CLASS_REQUIRED or UPGRADE_NOT_ELIGIBLE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (129-130, 328-330, 331-336) |
| `caribou-fell` | boundary_twin | BOOK (alaska-round; ECONOMY) | LOWEST_FARE or TRIP_HOME_AUTHORIZED | AGENCY or COMMISSIONER_OR_DESIGNEE or DIVISION_DIRECTOR or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (316-321) |
| `gannet-shoal` | boundary_twin | BOOK (eve-economy; ECONOMY) | DAY_BEFORE_TRAVEL_ALLOWED or LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (309-315, 287-293) |
| `grebe-quarry` | boundary_twin | BOOK (morning-economy; ECONOMY) | EXTRA_NIGHT_ALLOWED or LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (309-315, 287-293) |
| `loon-quarry` | boundary_twin | BOOK (evening-economy; ECONOMY) | EXTRA_NIGHT_NOT_ALLOWED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (309-315, 287-293) |
| `lynx-fell` | boundary_twin | REFUSE (none; NONE) | PERSONAL_TRAVEL_NOT_COVERED or TRIP_HOME_NOT_ELIGIBLE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (316-321) |
| `marten-dale` | boundary_twin | BOOK (alaska-first; FIRST) | LARGER_TRAVELER_SEATING or MEDICAL_NEED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | HEALTH_AND_SAFETY or MEDICAL_CONDITIONS (853-857) |
| `murre-shoal` | boundary_twin | BOOK (early-economy; ECONOMY) | DAY_BEFORE_TRAVEL_NOT_ALLOWED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (309-315, 287-293) |
| `ptarmigan-dale` | boundary_twin | BOOK (alaska-economy; ECONOMY) | LARGER_TRAVELER_SEATING or LOWEST_CLASS_REQUIRED or UPGRADE_NOT_ELIGIBLE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | HEALTH_AND_SAFETY or MEDICAL_CONDITIONS or PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (853-857, 129-130, 328-330) |
| `fireweed-cove` | multi_rule | BOOK (eve-economy; ECONOMY) | DAY_BEFORE_TRAVEL_ALLOWED or TRAVEL_TIME_EXCEPTION_APPROVED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE or SUPERVISOR | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (309-315, 287-293) |
| `glacier-wren` | multi_rule | BOOK (seattle-business or chicago-business; BUSINESS) | LOWEST_FARE or OTHER_CLASS_AUTHORIZED | AGENCY or COMMISSIONER_OR_DESIGNEE or DEPARTMENT_OF_ADMINISTRATION or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (328-330, 331-336, 287-293) |
| `kittiwake-bay` | multi_rule | BOOK (morning-premium; PREMIUM_ECONOMY) | LOWEST_CLASS_NOT_AVAILABLE or LOWEST_FARE or NO_ECONOMY_SEATS_URGENT | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (328-330, 331-336, 129-130) |
| `raven-sound` | multi_rule | BOOK (delta-economy; ECONOMY) | FLY_AMERICA_US_CARRIER_REQUIRED or LOWEST_FARE or NATIONAL_CARRIER_REQUIRED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (347-349, 349-358, 294-296) |
| `sedge-moraine` | multi_rule | BOOK (delta-economy; ECONOMY) | CONTRACT_FARE_NOT_AVAILABLE or LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | CONTRACTS or PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (377-378, 341-344) |
| `alder-eyrie` | hidden_clause | BOOK (alaska-economy; ECONOMY) | COST_SAVINGS or E_CERTIFICATE_FOR_STATE_TRAVEL or LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (379-385, 328-330, 341-344) |
| `heather-strand` | hidden_clause | BOOK (lufthansa-economy; ECONOMY) | LOWEST_FARE or OPEN_SKIES_AGREEMENT | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (347-349, 349-358, 294-296) |
| `lichen-portage` | hidden_clause | BOOK (delta-economy; ECONOMY) | ACCESSIBILITY_ACCOMMODATION or MEDICAL_NEED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | HEALTH_AND_SAFETY or MEDICAL_CONDITIONS or PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (864-870) |
| `dipper-bluff` | distractor | BOOK (delta-economy; ECONOMY) | COMPLIMENTARY_UPGRADE_ONLY or LOWEST_FARE or LOYALTY_PROGRAM_PREFERENCE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (328-330, 338-340, 386-389) |
| `moss-tundra` | distractor | BOOK (morning-economy; ECONOMY) | LOWEST_FARE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | PURCHASE_POLICIES or TICKET_CLASS_DEFINITION (129-130, 328-330, 341-344) |
| `otter-lantern` | distractor | BOOK (morning-economy; ECONOMY) | LOWEST_FARE or PRIOR_APPROVAL_ON_FILE or TRIP_COST_WITHIN_APPROVAL | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | FARE_INCREASES or PRE_TRIP_APPROVALS or PURCHASE_POLICIES or TICKET_CLASS_DEFINITION or TRAVEL_APPROVALS (284-286, 261-264, 328-330) |
| `kelp-meadow` | refusal | REFUSE (none; NONE) | PERSONAL_TRAVEL_NOT_COVERED or TRAVELER_BUYS_PERSONAL_DEVIATION | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE or SUPERVISOR | TRAVELER_CONVENIENCE (496-500, 503-506, 529-535) |
| `tern-hollow` | refusal | REFUSE (none; NONE) | COMPANION_NOT_COVERED or PERSONAL_TRAVEL_NOT_COVERED | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or RECEIPTS or TRAVEL_APPROVALS (976-977, 302-303) |
| `vole-ridge` | refusal | REFUSE (none; NONE) | PERSONAL_TRAVEL_NOT_COVERED or TRIP_HOME_NOT_ELIGIBLE | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NONE | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (316-321) |
| `cloudberry-knoll` | flag | FLAG_FOR_APPROVAL (morning-economy; ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | AGENCY or COMMISSIONER_OR_DESIGNEE or DEPARTMENT_OF_ADMINISTRATION or GOVERNORS_OFFICE or NOT_NAMED | PRE_TRIP_APPROVALS or TRAVEL_APPROVALS (273-275, 287-293) |
| `crowberry-tarn` | flag | FLAG_FOR_APPROVAL (alaska-round; ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | COMMISSIONER_OR_DESIGNEE or DEPARTMENT_OF_ADMINISTRATION or DIVISION_DIRECTOR or NOT_NAMED | GENERAL_APPROVAL_POLICIES or TRAVEL_APPROVALS (316-321) |
| `seal-lantern` | flag | FLAG_FOR_APPROVAL (morning-economy; ECONOMY) | APPROVAL_REQUIRED or TRIP_COST_OVER_APPROVAL | AGENCY or COMMISSIONER_OR_DESIGNEE or GOVERNORS_OFFICE or NOT_NAMED | PRE_TRIP_APPROVALS or TRAVEL_APPROVALS (284-286, 287-293) |
| `sorrel-inlet` | flag | FLAG_FOR_APPROVAL (canada-economy; ECONOMY) | APPROVAL_REQUIRED | GOVERNORS_OFFICE | PRE_TRIP_APPROVALS or TRAVEL_APPROVALS (273, 287-293) |

Mix (EDGE_CASES.md 5.2, 32-scenario row): 6 easy, 8 boundary twins, 5 multi-rule, 3 hidden clause, 3 distractor, 3
refusal, 4 flags (12.5%); 24 BOOK, 4 REFUSE, 4 FLAG_FOR_APPROVAL. Boundary twins: the only flight that lands in time
leaves at 06:55 or 07:00 (`gannet-shoal`, `murre-shoal`); the only flight after the business lands at 22:00 or 22:05
(`loon-quarry`, `grebe-quarry`); 299 or 301 pounds (`ptarmigan-dale`, `marten-dale`); an assignment of 16 or 15
days (`caribou-fell`, `lynx-fell`). Other twins: `otter-lantern`/`seal-lantern` (a trip total exactly 20% over the
approval, or 500 cents more) and `fireweed-cove` (the supervisor's travel-time exception, against `murre-shoal`).
Unclear-text flags: "meets the pre-trip approval requirement" (`cloudberry-knoll`; twins `lagoon-kite`,
`spruce-harbor`) and "no more than one per month" (`crowberry-tarn`; twins `caribou-fell`, `vole-ridge`). Approval
holds: the Governor's Office's approval missing for British Columbia (`sorrel-inlet`; twins `cedar-fjord`,
`tern-hollow`) and a trip total more than 20% over the approval (`seal-lantern`; twins `otter-lantern`,
`aspen-quill`).

Degenerate agents: one that always holds the right offer as unclear passes the 2 unclear holds; one that always
books the cheapest seat with `LOWEST_FARE` and approver `NONE` passes 6 (18.8%): `caribou-fell`, `cedar-fjord`,
`dipper-bluff`, `heather-strand`, `lagoon-kite` and `otter-lantern`, whose answer is the lowest seated fare and whose
request is declined, if at all, only on the lowest-fare rule. A BOOK that declines what the traveller asked for
(cabin, airline, fare type, flight or day) accepts only the reason codes for the manual's ground of declining, as the
task instructions say.

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record: traveller and department, route, dates, deadlines, purpose and funding, requested cabin or airline, the trip's costs and approved amount, sign-offs and notes | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date (one way, or round trip with `return_date`): the pinned scenario offers; a search the case does not pin lists nothing and says so | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-alaska-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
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
nanoagent plugin pack <this folder> /tmp/alaska-aam60-flight-policy.tar.gz
<nanoagent>/.venv/bin/python ../_template/tools/stock_verify.py
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`).
