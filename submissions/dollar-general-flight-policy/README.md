# Dollar General Travel Policy Flight Booking

**Source of the handbook:** http://ctp.travelinc.com/CompanyForms/DollarGeneral/Dollar_General_Travel_Expense_Policy_2013.pdf. The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares and trips are synthetic.

**No affiliation with Dollar General Corporation.** The handbook is the company's *Travel & Expense and Corporate
Card Use Policy* (2013), a PDF a travel agency hosted publicly, bundled verbatim for research. Do not publish this
plugin before the course staff confirm that a verbatim corporate handbook may be redistributed (MASTER_PLAN section
4: corporate plugins wait for the instructor's answer).

A `nanoagent.plugin/v0001` plugin. An agent handles one traveller's flight request under the company's real travel
policy: it reads the trip record, searches a simulated flight world and submits **BOOK**, **REFUSE** or
**FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and policy section. A deterministic Python verifier,
with no LLM, rebuilds the offers and the policy's answer itself and checks every field. Built from the
original-handbook template (`handbook_plugins/_template`); `tests/build_scenarios.py` writes the scenario files.

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 6,528 words, 632 lines, sha256 `8d62891b...6fdd7`, equal to
`pilot_work/originals/dollar-general/frozen/SHA256SUMS`) is never paraphrased, and the task text restates no rule.
Under stock NanoAgent the agent does not see it: the plugin then runs as the `off` baseline. The `harness.policy`
switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch `policy-switch`) adds it to the system prompt:
`harness.policy: full` adds all of it, and the selection methods add parts of it. These plugins are meant to run
with `query: instructions+input`, so a selector sees the traveller's request.

**Size.** The policy is 43,527 characters. Calibrated on the paid Thornton and NJC runs (DeepSeek tokens, about 0.2
a character of handbook plus 1,800 for instructions and schemas), the first call under `full` is about 10,500 input
tokens; the trip record adds 250 to 500 and a search 800 to 2,300 (3 to 11 offers). A 3-call run (`get_trip`,
`search_flights`, `submit`) is about 34,000 to 37,000 input tokens, and the final-message call after `submit`
(about 13,500) still runs. The two cases with a second search (`lark-bramble`, `mallow-spire`) make 4 calls,
about 51,000 before the final message. Every run stays under the hosted cap of 65,536 tokens; a repeated search on
a 4-call case would come close (about 64,000 to 66,000).

## Task

- **Input:** `TaskInput`: `scenario` (one of 24 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on the trip's route and date (and on the other day to leave when
  the record names one), then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing),
  `reason_code`, `approver` and `clause`, each from a closed list. The reason list is the template's shared list
  plus six codes of this policy (`INTERCONTINENTAL_BUSINESS_CLASS`, `CLASS_EXCEPTION_APPROVED`,
  `SHORT_NOTICE_APPROVED`, `REQUESTED_TIME_WINDOW`, `COMBINED_TRIP_NO_EXTRA_COST`, `COMBINED_TRIP_EXTRA_COST`)
  and ten decoy codes from other handbooks' rules. Fares are in cents of US dollars (`currency: USD`).
- **Success:** every field is one the answer key accepts; the cabin is graded as the chosen offer's own. Score =
  fields right / 6.
- **No hidden facts:** no scenario has `answer_key_inputs`. Facts a booking tool would not show by itself are in
  the trip record: where the employee works (Store Support Center or store, which decides who pre-approves the
  trip), the requested time and whether it is a departure or an arrival, colleagues already ticketed (department,
  officer or not), a hardship on file, and each sign-off's role, subject and whether it went to the Travel
  Administrator in writing.

| Scenario | Category | Expected decision (offer; cabin) | Reason | Approver | Clause (frozen lines) |
|---|---|---|---|---|---|
| `amber-kiln` | easy | BOOK (united-economy; ECONOMY) | LOWEST_FARE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 257, 253) |
| `birch-lagoon` | easy | BOOK (atlanta-economy; ECONOMY) | COST_SAVINGS or LOWEST_FARE | DISTRICT_MANAGER or NONE | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 257, 263, 253) |
| `cinder-moth` | easy | BOOK (alaska-economy; ECONOMY) | UPGRADE_NOT_ELIGIBLE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 253, 257) |
| `dove-quarry` | easy | BOOK (ana-business; BUSINESS) | INTERCONTINENTAL_BUSINESS_CLASS or UPGRADE_NOT_ELIGIBLE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or INTERNATIONAL_TRAVEL or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 240-242, 244-245, 257) |
| `elm-sparrow` | easy | BOOK (united-economy; ECONOMY) | LOWEST_FARE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or INTERNATIONAL_TRAVEL or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 240-242, 257) |
| `fable-orchid` | boundary_twin | BOOK (mid-economy; ECONOMY) | LOWEST_FARE or REQUESTED_TIME_WINDOW | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 257, 261-262, 253) |
| `garnet-sluice` | boundary_twin | BOOK (early-economy; ECONOMY) | LOWEST_FARE or REQUESTED_TIME_WINDOW | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 257, 261-262, 253) |
| `hazel-tarn` | boundary_twin | BOOK (chicago-economy; ECONOMY) | ALTERNATE_ROUTE_TOO_EXPENSIVE or ALTERNATE_ROUTE_WITHIN_MARGIN or COST_SAVINGS or LOWEST_FARE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 257, 263, 264, 253) |
| `ivory-wick` | boundary_twin | BOOK (nonstop-economy; ECONOMY) | ALTERNATE_ROUTE_WITHIN_MARGIN or LOWEST_FARE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 257, 263, 253) |
| `juniper-crag` | boundary_twin | BOOK (delta-economy; ECONOMY) | LOWEST_FARE or TRAVELLER_LIMIT_PER_FLIGHT | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVELING_TOGETHER or TRAVEL_AUTHORIZATION (181-185, 296-299, 257, 253) |
| `kestrel-mire` | boundary_twin | BOOK (american-economy; ECONOMY) | LOWEST_FARE or TRAVELLER_LIMIT_PER_FLIGHT | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVELING_TOGETHER or TRAVEL_AUTHORIZATION (181-185, 296-299, 257, 253) |
| `lark-bramble` | multi_rule | BOOK (saturday-delta; ECONOMY) | COMBINED_TRIP_NO_EXTRA_COST or COST_SAVINGS or LOWEST_FARE | COMPANY_OFFICER or NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or LOWEST_AIRFARE or PREFERRED_AIRLINES or SATURDAY_STAY or SPOUSE_AND_PERSONAL or TRAVEL_AUTHORIZATION (181-185, 222-225, 257, 289-291) |
| `mallow-spire` | multi_rule | BOOK (monday-delta; ECONOMY) | COMBINED_TRIP_EXTRA_COST or PERSONAL_TRAVEL_NOT_COVERED | COMPANY_OFFICER or NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or LOWEST_AIRFARE or PREFERRED_AIRLINES or SATURDAY_STAY or SPOUSE_AND_PERSONAL or TRAVEL_AUTHORIZATION (181-185, 222-225, 231-232, 257, 289-291) |
| `nettle-fjord` | multi_rule | BOOK (alaska-economy; ECONOMY) | LOWEST_FARE or SHORT_NOTICE_APPROVED | COMPANY_OFFICER or NONE or SENIOR_MANAGER | ADVANCED_BOOKING or AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 198-201, 257, 253) |
| `oriole-dune` | multi_rule | BOOK (aircanada-business; BUSINESS) | CLASS_EXCEPTION_APPROVED or LOWEST_FARE | COMPANY_OFFICER or NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or INTERNATIONAL_TRAVEL or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 240-242, 257, 261-262) |
| `plum-cairn` | hidden_clause | BOOK (atlanta-economy; ECONOMY) | COST_SAVINGS or LOWEST_FARE or REQUESTED_TIME_WINDOW | DISTRICT_MANAGER or NONE | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 261-262, 263, 257, 253) |
| `quince-heath` | hidden_clause | BOOK (miami-business; BUSINESS) | COST_SAVINGS or INTERCONTINENTAL_BUSINESS_CLASS or LOWEST_FARE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or INTERNATIONAL_TRAVEL or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 240-242, 263, 257) |
| `rook-meadow` | distractor | BOOK (alaska-economy; ECONOMY) | LOWEST_FARE | NONE or SENIOR_MANAGER | ADVANCED_BOOKING or AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 198-201, 257, 253) |
| `sorrel-ledge` | distractor | BOOK (american-economy; ECONOMY) | LOWEST_FARE or LOYALTY_PROGRAM_PREFERENCE | NONE or SENIOR_MANAGER | AIRLINE_RESERVATIONS or AIR_TRAVEL or CLASS_OF_SERVICE or FREQUENT_FLYER or LOWEST_AIRFARE or PREFERRED_AIRLINES or TRAVEL_AUTHORIZATION (181-185, 213-214, 264, 281-282, 257, 253) |
| `thistle-bay` | refusal | REFUSE (none; NONE) | COMPANION_NOT_COVERED or OUTSIDE_POLICY_SCOPE or PERSONAL_TRAVEL_NOT_COVERED | NONE or SENIOR_MANAGER | FAMILY_EXPENSES or SPOUSE_AND_PERSONAL (219-221, 554-555) |
| `umber-vale` | refusal | REFUSE (none; NONE) | OUTSIDE_POLICY_SCOPE or PERSONAL_TRAVEL_NOT_COVERED | NONE | APPROVED_USES or CARD_EXPENSES or CORPORATE_CARD or PURPOSE_AND_SCOPE or RESPONSIBILITY (86-88, 92-94, 32-35) |
| `vetch-harbor` | flag | FLAG_FOR_APPROVAL (afternoon-economy, morning-business; BUSINESS or ECONOMY) | UNCLEAR_POLICY_TEXT | COMPANY_OFFICER or NOT_NAMED or TRAVEL_ADMINISTRATOR | CLASS_OF_SERVICE (253-255) |
| `wren-cobble` | flag | FLAG_FOR_APPROVAL (alaska-economy; ECONOMY) | ADVANCE_PURCHASE_TOO_LATE or APPROVAL_REQUIRED | COMPANY_OFFICER | ADVANCED_BOOKING (198-201, 257) |
| `yarrow-pike` | flag | FLAG_FOR_APPROVAL (aircanada-business, later-economy; BUSINESS or ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | COMPANY_OFFICER or NOT_NAMED or TRAVEL_ADMINISTRATOR | INTERNATIONAL_TRAVEL (240-242, 242-244, 261-262) |

Mix (EDGE_CASES.md 5.2, 24 row): 5 easy, 6 boundary twins, 4 multi-rule, 2 hidden clause, 2 distractor, 2 refusal,
3 flags (12.5%). Decisions: 19 BOOK (3 business, 16 economy), 2 REFUSE, 3 FLAG_FOR_APPROVAL. Twin pairs: the cheapest
flight 115 against 125 minutes after the requested 08:00 (`fable-orchid`, `garnet-sluice`; "within two hours",
line 261); a connection saving 10,000 against 9,900 cents on a nonstop request (`hazel-tarn`, `ivory-wick`;
"savings of $100 or more", line 263); four against five employees of one department on the 08:05 flight (the cheaper 06:20 already carries four)
(`juniper-crag`, `kestrel-mire`; "must not exceed ... four employees from the same department", lines 296-297).
`lark-bramble` and `mallow-spire` are multi-rule twins (the personal day's fare below or above the business day's).
The seven-day rule ("less than seven (7) days", lines 200-201) is tested by `rook-meadow` (7 days: book),
`nettle-fjord` (6 days, officer approval on file: book) and the flag `wren-cobble` (6 days, none: hold).

**Rules the policy has, and does not have.** It has no flight-duration threshold (cabins turn on destination:
domestic coach, coach within the continent, business class from North America to other continents), so
`rules.DURATION_RULES` is empty and `rules.over` raises; no refundable-fare rule; no overnight-stop rule; no
round-trip case. The Saturday-night stay-over clause (lines 288-294) binds combined trips (lines 225-227) and
agrees with the combined-travel rule, so `lark-bramble` and `mallow-spire` accept its section. The 50-mile alternative-airport guideline (line 265, "should be considered") is soft and untested.

Each unclear point of the text is one flag with clear twins on both sides:

- **A contradiction.** Line 253, "There are no exceptions to this policy." (domestic coach), against lines 254-255,
  "Hardship situations will be considered, but must be pre-approved in writing by your Company officer".
  `vetch-harbor` (a hardship and the officer's written pre-approval on file, business asked) holds the business
  or the coach fare; twins `cinder-moth` (no hardship: coach) and `oriole-dune` (an approved exception within the continent:
  business).
- **Unclear words.** Lines 242-244, "Business fare upgrades are only permitted if non -upgradeable fares are
  unavailable on any flights within a two hour travel window." `yarrow-pike` (Toronto, every coach seat within
  two hours of the requested time sold out): either a permitted move up to business or coach on a later flight;
  both held offers are accepted, and `APPROVAL_REQUIRED` beside `UNCLEAR_POLICY_TEXT` (on the second reading business
  waits for an officer's exception). Twins `elm-sparrow` (coach open: coach) and `oriole-dune` (the same flights,
  business approved by an officer: business on either reading).
- **Approval required.** `wren-cobble`: booked 6 days ahead with a valid reason but no officer approval: hold the
  lowest fare for the officer (never "no compliant offer"). Twins `rook-meadow` (the same trip booked a day earlier, 7 days) and `nettle-fjord` (the same
  trip with the officer's approval on file).

Approvers (template SYNC_NOTES 4' and 4(b)): every BOOK relies on the trip's pre-approval on file (senior manager
for the Store Support Center, District Manager for stores, lines 181-185), so that role and `NONE` are accepted,
plus any other sign-off on file it uses (the officer's) or weighs and leaves unused. A refusal accepts `NONE` and
any role on file. The `wren-cobble` hold accepts only the awaited `COMPANY_OFFICER`; the two unclear holds accept
`NOT_NAMED`, `COMPANY_OFFICER` (who approves exceptions and hardships) or `TRAVEL_ADMINISTRATOR`.

Accept sets: on BOOK every defensible code is accepted beside the specific one (`LOWEST_FARE` too, since every
booking is the lowest fare the guidelines allow), except on a booking that declines what the traveller asked for:
the task instructions then say the reason code gives why the request is declined, so only the codes of the
handbook's ground are accepted (`cinder-moth`, `dove-quarry`, `mallow-spire`). A nonstop declined because the cheaper connection passes the handbook's specific savings or margin test, part of its lowest-logical-fare rule, accepts `LOWEST_FARE` beside the specific codes (lead's decision, the same in every plugin): `hazel-tarn` (line
263's $100 test). `sorrel-ledge` keeps
`LOWEST_FARE` beside `LOYALTY_PROGRAM_PREFERENCE`, because lines 213-214 and 281-282 decline the chosen airline on
the lowest-fare rule itself (any cheaper fare wins, with no threshold). The sections are the two lowest-fare headings, the class
heading (Class of Service domestic, International Travel otherwise), Travel Authorization, plus the section of any
rule the trip touches. Background offers: 3 per pinned search, floored far above every pinned fare; 0 on
`plum-cairn`, `yarrow-pike` and `oriole-dune`, where a background flight inside the time window could change the answer.
`handbook.json` `background_offers` is 0, so a search the case does not pin lists nothing and says so.

Degenerate agents (`tests/test_verifier.py`): one that always holds the right offer as unclear passes 2 cases
(`vetch-harbor`, `yarrow-pike`); one that always books the cheapest seat with `LOWEST_FARE`, `NONE` and the
right section passes 8 (the cases whose answer is the cheapest seat and whose request, if any, is granted or
declined on the lowest-fare rule or its connection test; it fails every business, window, colleague, declined-request, refusal and hold
case).

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record: traveller, workplace, route, dates, purpose, requested cabin, routing, time and airline, sign-offs, colleagues' flights | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date: the pinned scenario offers plus seeded background offers on those searches only; a search the case does not pin lists nothing and says so | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-dollar-general-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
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
- `tests/BUILD_NOTES.md`: build decisions, check outputs and the blind read; `tests/AUDIT_NOTES.md`: the audit.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
python3 ../_template/check_shared.py .
# from a NanoAgent checkout (read-only use):
nanoagent plugin inspect <this folder>
nanoagent plugin pack <this folder> /tmp/dollar-general-flight-policy.tar.gz
# from this folder, with that checkout's Python:
/path/to/nanoagent/nanoagent/.venv/bin/python ../_template/tools/stock_verify.py
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`).
