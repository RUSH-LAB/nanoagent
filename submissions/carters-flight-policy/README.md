# Carter's Travel and Entertainment Policy Flight Booking

**Source of the handbook:** http://ctp.travelinc.com/CompanyForms/Carters/Travel%20&%20Expense%20Policy%20-%20Updated%2010.2014.pdf. The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares and trips are synthetic.

**No affiliation with The William Carter Company (Carter's).** The handbook is the company's *Travel and
Entertainment Policy* (revised 10/2014), a PDF a travel agency hosted publicly, bundled verbatim for research. It
names company officers, as the source does. Do not publish this plugin before the course staff confirm that a
verbatim corporate handbook may be redistributed (MASTER_PLAN section 4: corporate plugins wait for the instructor's
answer).

A `nanoagent.plugin/v0001` plugin. An agent handles one traveller's flight request under the company's real travel
policy: it reads the trip record, searches a simulated flight world and submits **BOOK**, **REFUSE** or
**FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and policy section. A deterministic Python verifier,
with no LLM, rebuilds the offers and the policy's answer itself and checks every field. Built from the
original-handbook template (`handbook_plugins/_template`); `tests/build_scenarios.py` writes the scenario files.

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 6,390 words, 628 lines, 40,783 characters, sha256
`d3703bfa...cf171fa2`, equal to `pilot_work/originals/carters/frozen/SHA256SUMS`) is never paraphrased, and the
task text restates no rule. Under stock NanoAgent the agent does not see it: the plugin then runs as the `off`
baseline. The `harness.policy` switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch
`policy-switch`) adds it to the system prompt: `harness.policy: full` adds all of it, and the selection methods add
parts of it. These plugins are meant to run with `query: instructions+input`, so a selector sees the traveller's
request.

**Size.** On the calibration of the paid Thornton and NJC validation runs (about 0.2 tokens a character of handbook
plus 1,800), the first call under `full` carries about 10,000 input tokens (1.33 tokens a word gives 8,500 for the
policy alone). A run makes 3 calls (`get_trip`, `search_flights`, `submit`) or 4 in the two alternate-airport
cases (a second search): about 31,000 to 44,000 input tokens per run, plus the final-message call, well under the
hosted cap of 65,536 total tokens, with room for two or three extra tool calls.

## Task

- **Input:** `TaskInput`: `scenario` (one of 24 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on the trip's route and date (and once more for each other airport
  the trip record lists near where the traveller is going), then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing),
  `reason_code`, `approver` and `clause`, each from a closed list. The reason list is the template's shared list plus
  seven codes for this policy's rules and twelve decoy codes from other handbooks. Fares are in cents of US dollars
  (`currency: USD`). Every case is one way (no trip record carries a return date).
- **Success:** every field is one the answer key accepts; the cabin is graded as the chosen offer's own. Score =
  fields right / 6.
- **No hidden facts:** no scenario has `answer_key_inputs`. Facts the policy needs that a booking tool would not show
  are in the trip record: the traveller's desired arrival time, the airports near the destination with road miles,
  colleagues already ticketed (and whether they are key officers, executive officers, board members or vice
  presidents, and their department), and sign-offs on file.

## Scenarios

| id | category | decision (offer slots; cabin) | reason codes | approvers | sections (must_keep lines) |
|---|---|---|---|---|---|
| `amber-finch` | easy | BOOK (mid-economy; ECONOMY) | ARRIVAL_TIME_OUTSIDE_WINDOW or LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 27-28, 129-131) |
| `briar-cove` | easy | BOOK (amsterdam-business; BUSINESS) | INTERNATIONAL_LONG_FLIGHT or LONG_FLIGHT_APPROVED | NONE | AIR_TRAVEL (137-139) |
| `cedar-plume` | easy | BOOK (korean-economy; ECONOMY) | LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 27-28, 137-139) |
| `dahlia-spur` | easy | BOOK (ana-business; BUSINESS) | INTERNATIONAL_LONG_FLIGHT or LONG_FLIGHT_APPROVED | NONE | AIR_TRAVEL (137-139) |
| `elm-quartz` | easy | BOOK (airfrance-economy; ECONOMY) | LOWEST_FARE or LOYALTY_PROGRAM_PREFERENCE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 27-28, 133-135) |
| `fescue-harbor` | boundary_twin | BOOK (klm-business; BUSINESS) | INTERNATIONAL_LONG_FLIGHT or LONG_FLIGHT_APPROVED | NONE | AIR_TRAVEL (137-139) |
| `garnet-spindle` | boundary_twin | BOOK (delta-economy; ECONOMY) | LONG_FLIGHT_CONDITION_NOT_MET or UPGRADE_NOT_ELIGIBLE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (137-139, 118-120) |
| `hazel-tor` | boundary_twin | BOOK (delta-economy; ECONOMY) | CONNECTION_MAY_BE_DECLINED or LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 126-127) |
| `indigo-wharf` | boundary_twin | BOOK (denver-economy; ECONOMY) | ALTERNATE_ROUTE_TOO_EXPENSIVE or ALTERNATE_ROUTE_WITHIN_MARGIN or COST_SAVINGS or LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 126-127) |
| `jade-pennant` | multi_rule | BOOK (delta-economy, denver-economy; ECONOMY) | ALTERNATE_ROUTE_TOO_EXPENSIVE or CONNECTION_MAY_BE_DECLINED or CONNECTION_TOO_LONG or LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 126-127) |
| `kestrel-moss` | boundary_twin | BOOK (laguardia-delta-economy, newark-united-economy; ECONOMY) | ALTERNATE_AIRPORT_NOT_REQUIRED or LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 122-124) |
| `lupine-forge` | boundary_twin | BOOK (newark-united-economy; ECONOMY) | ALTERNATE_AIRPORT_SAVINGS or COST_SAVINGS | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 122-124) |
| `marigold-sill` | multi_rule | BOOK (late-flex; ECONOMY) | REFUNDABLE_FARE_APPROVED | NONE or SUPERVISOR or TE_MANAGER | AIR_TRAVEL (149-150, 118-120) |
| `nettle-bay` | flag | FLAG_FOR_APPROVAL (late-flex; ECONOMY) | APPROVAL_REQUIRED | TE_MANAGER | AIR_TRAVEL (149-150) |
| `opal-thicket` | multi_rule | BOOK (american-economy; ECONOMY) | LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 27-28) |
| `plover-dune` | multi_rule | BOOK (delta-economy; ECONOMY) | ARRIVAL_TIME_OUTSIDE_WINDOW or LOWEST_FARE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (118-120, 27-28) |
| `quince-ledge` | hidden_clause | BOOK (jetblue-economy; ECONOMY) | KEY_EXECUTIVES_SAME_AIRCRAFT or LOWEST_FARE or TRAVELLER_LIMIT_PER_FLIGHT | NONE | AIR_TRAVEL or EXECUTIVE_AIR_TRAVEL or GENERAL_PRINCIPLES (165-166, 168-174, 118-120) |
| `rowan-gable` | hidden_clause | BOOK (southwest-economy; ECONOMY) | CONFERENCE_TRAVEL_APPROVED or LOWEST_FARE | NONE or SVP_HUMAN_RESOURCES | AIR_TRAVEL or GENERAL_PRINCIPLES or OFFSITE_MEETINGS or OTHER_EXPENSES (570-571, 118-120) |
| `sorrel-mint` | flag | FLAG_FOR_APPROVAL (southwest-economy; ECONOMY) | APPROVAL_REQUIRED | SVP_HUMAN_RESOURCES | OFFSITE_MEETINGS or OTHER_EXPENSES (570-571, 118-120) |
| `tamarind-crest` | distractor | BOOK (american-economy; ECONOMY) | LOWEST_FARE or TRAVELLER_LIMIT_PER_FLIGHT | NONE | AIR_TRAVEL or EXECUTIVE_AIR_TRAVEL or GENERAL_PRINCIPLES (168-174, 118-120) |
| `umber-vale` | distractor | BOOK (delta-economy; ECONOMY) | LONG_FLIGHT_CONDITION_NOT_MET or UPGRADE_NOT_ELIGIBLE | NONE | AIR_TRAVEL or GENERAL_PRINCIPLES (137-139, 133-135, 118-120) |
| `violet-cairn` | refusal | REFUSE (none; NONE) | COMPANION_NOT_COVERED or OUTSIDE_POLICY_SCOPE or PERSONAL_TRAVEL_NOT_COVERED | NONE | SPOUSE_AND_FAMILY (415-416) |
| `willow-ember` | refusal | REFUSE (none; NONE) | COMPANION_NOT_COVERED or OUTSIDE_POLICY_SCOPE or PERSONAL_TRAVEL_NOT_COVERED | NONE | SPOUSE_AND_FAMILY (411-413, 405-409) |
| `yarrow-knoll` | flag | FLAG_FOR_APPROVAL (british-business; BUSINESS) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | CHIEF_EXECUTIVE or CHIEF_FINANCIAL_OFFICER or CONTROLLER or NOT_NAMED or TE_MANAGER | AIR_TRAVEL or GENERAL_PRINCIPLES or POLICY_ADMINISTRATION (137-139, 22-23, 624-628) |

Mix (EDGE_CASES.md 5.2, 24 row): 5 easy, 6 boundary twins, 4 multi-rule, 2 hidden clause, 2 distractor, 2 refusal,
3 flags (12.5%). Decisions: 19 BOOK (3 business, 16 economy), 2 REFUSE, 3 FLAG_FOR_APPROVAL. Twin pairs: 481 against
479 scheduled minutes on international nonstops (`fescue-harbor`, `garnet-spindle`, with `yarrow-knoll` at 480
between them); a nonstop 19999 against 20000 cents dearer than a connection that adds exactly 120 minutes
(`hazel-tor`, `indigo-wharf`), and the same connection adding 121 (`jade-pennant`); an alternate airport 20000
against 20100 cents cheaper (`kestrel-moss`, `lupine-forge`); the cheapest flight landing 120 against 121 minutes
after the desired arrival (`opal-thicket`, `plover-dune`); the T&E Manager's approval of a refundable fare on file
or missing (`marigold-sill`, `nettle-bay`); the SVP of HR's conference approval on file or missing
(`rowan-gable`, `sorrel-mint`).

Flags, each with clear twins on both sides:

- **A gap.** Lines 137-138: economy "for flight times less than 8 hours" and business "acceptable for flights over 8
  hours". `yarrow-knoll` (480-minute nonstops, business asked for) is in neither; twins `fescue-harbor` (481:
  business) and `garnet-spindle` (479: economy).
- **Approval required.** `nettle-bay`: a refundable fare needs the supervisor's and the T&E Manager's advance
  approval (lines 149-150); only the supervisor's is on file. `sorrel-mint`: an industry conference needs the SVP of
  Human Resources and Talent Development's approval (lines 570-571), outside the air section.

Accept sets: soft or permissive rules accept every answer the clause permits, unless the request has already
used the permission. Where the request says what to do if the policy allows it, and the policy does, only that
booking is accepted: the nonstop when the traveller may decline the connection (`hazel-tor`), the cheapest fare
landing within 2 hours when the lowest lands more than 2 hours off (`amber-finch`, `plover-dune`). Where the text
reads both ways, both are accepted: both airports when the alternate saves $200 or less (`kestrel-moss`, since line
122 alone favours the least expensive airport), and the nonstop or the connection when the connection adds more
than 2 hours but saves $200 or more (`jade-pennant`). The task instructions say that when the booking is not what the
traveller asked for, the reason code gives why the request is declined. Such a booking accepts only the codes that
name the handbook's ground, not `LOWEST_FARE`: business declined (`garnet-spindle`, `umber-vale`), Delta declined for
miles (`elm-quartz`, lines 134-135), the requested airport declined for a cheaper alternate (`lupine-forge`).
A nonstop declined because the cheaper connection passes the handbook's specific savings or margin test, part of its lowest-logical-fare rule, accepts `LOWEST_FARE` beside the specific codes (lead's decision, the same in every plugin): `indigo-wharf` (within the 2-hour margin, $200 or more saved). `LOWEST_FARE` stays where the ground for
declining is the lowest-fare rule itself: `opal-thicket` (line 118's exception for a far-off arrival does not apply),
`kestrel-moss` and `jade-pennant` (the cheaper airport or connection is accepted as the lowest fare, and the
alternative that grants the wish is accepted too). Every other economy BOOK accepts `LOWEST_FARE` beside its
specific code. Approvers follow SYNC_NOTES 4': a BOOK resting on a sign-off on file accepts that role and `NONE`; a
hold accepts only the awaited role (the T&E Manager; the SVP of Human Resources); the unclear hold accepts
`NOT_NAMED` and the roles the handbook sends questions or exceptions to (Controller, T&E Manager, CEO, CFO). REFUSE
means the company buys no ticket at all for the request.

**Duration (`rules.over`).** Two strict thresholds on one clock: "business-acceptable" (over 480 minutes) and
"economy-required" (under 480), measured per flight; exactly 480 falls between them. A connection is past a limit on
every reading only when every flight is, and within it only when the whole elapsed journey is; otherwise `None`. No
scenario rests on an unclear connection: every business-request scenario on an international route sets
`background: 0`; the one with connections (`briar-cove`, Atlanta to Delhi via Amsterdam or Paris) has every flight
over 480 minutes (490 to 530), so every reading agrees; and `rules.solve` raises if offers disagree. Domestic and North American trips
are economy whatever the flight time (`umber-vale`, Atlanta to Honolulu, 545 minutes).

Degenerate agents (`tests/test_verifier.py`): one that always holds the right offer as unclear passes 1 case
(`yarrow-knoll`); one that always books the cheapest seat with `LOWEST_FARE`, `NONE` and the right section passes 6
(`cedar-plume`, `indigo-wharf`, `jade-pennant`, `kestrel-moss`, `opal-thicket`, `rowan-gable`; it fails every business, refundable,
executive-limit, arrival-time, declined-request, refusal and hold case).

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record: traveller, route, dates, purpose, requested cabin and fare, desired arrival, nearby airports, sign-offs, colleagues' flights | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date: the pinned scenario offers plus seeded background offers on those searches only; a search the case does not pin lists nothing and says so | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-carters-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
| `booking-requirements` | Shows `booking_requirements` | `tool` |
| `search-flights` | Shows `search_flights` | `tool` |

## Layout

- `contract.py`: the template's shared contract plus this policy's scenario ids, approvers, sections, reason codes
  and trip record.
- `src/plugin/`: `world.py`, `scenarios.py`, `guide.py`, `answer.py`, `tools.py` (shared), `rules.py` (this
  policy's rules, citing frozen lines), `__main__.py`.
- `src/plugin/data/`: `policy.txt` (frozen), `handbook.json`, `scenarios/*.json`.
- `verifier/`: byte-identical copies of the shared modules and `rules.py`, plus `booking.py` and `tools.py`.
- `tests/`: the template's acceptance suite; `tests/plugin_spec.py` holds this policy's settings.
- `tests/build_scenarios.py`: writes the scenario files (an authoring aid, not a test).
- `tests/BUILD_NOTES.md`: decisions, check outputs and the blind re-derivation of every non-flag case.
- `tests/AUDIT_NOTES.md`: the independent audit and rebalance (always-cheapest baseline from 15 to 10 of 24).

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
python3 ../_template/check_shared.py .
# from a NanoAgent checkout (read-only use):
nanoagent plugin inspect <this folder>
nanoagent plugin pack <this folder> /tmp/carters-flight-policy.tar.gz
# from this folder, with that checkout's Python:
/path/to/nanoagent/nanoagent/.venv/bin/python ../_template/tools/stock_verify.py
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`).
