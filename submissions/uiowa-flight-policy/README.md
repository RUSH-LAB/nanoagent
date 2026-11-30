# University of Iowa Travel Manual Flight Booking

**Source of the handbook:** https://ap-purchasing.fo.uiowa.edu/sites/ap-purchasing.fo.uiowa.edu/files/2026-03/travel_manual_2019-reviewed.pdf. The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares and trips are synthetic.

**No affiliation with the University of Iowa.** The handbook is the University's public *Travel Manual* (Travel
Department, updated 7/9/2019), bundled verbatim for research. Its source URL was not recorded when the PDF was
collected (the manual names www.uiowa.edu/ap-purchasing/travel); confirm the public URL before publishing.

A `nanoagent.plugin/v0001` plugin. An agent handles one traveller's flight request under the University's real
travel manual: it reads the trip record, searches a simulated flight world and submits **BOOK**, **REFUSE** or
**FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and manual section. A deterministic Python verifier,
with no LLM, rebuilds the offers and the manual's answer itself and checks every field. Built from the
original-handbook template (`handbook_plugins/_template`); `tests/build_scenarios.py` writes the scenario files.

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 6,263 words, 529 lines, 46,275 characters, sha256
`47b35d5a...bd86005`, equal to `pilot_work/originals/uiowa/frozen/SHA256SUMS`) is never paraphrased, and the task
text restates no rule. Under stock NanoAgent the agent does not see it: the plugin then runs as the `off` baseline.
The `harness.policy` switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch `policy-switch`) adds it
to the system prompt: `harness.policy: full` adds all of it, and the selection methods add parts of it. These
plugins are meant to run with `query: instructions+input`, so a selector sees the traveller's request.

**Size.** Calibrated on the paid Thornton and NJC validation runs (about 0.2 tokens a character of handbook plus
1,800 for the rest of the first prompt), the first call under `full` is about 11,100 input tokens, the second about
11,600 (plus the trip record) and the third 12,500 to 13,500 (plus 2 to 8 offers). A 3-call run (`get_trip`,
`search_flights`, `submit`) is about 35,000 to 36,500 input tokens and ends near 51,000 with the final message and
output: under the hosted cap of 65,536, with room for one repeated call but not two.

**The world.** The shared flight world has no Iowa airport (Cedar Rapids, Des Moines and Moline are missing), so
trips leave from Chicago O'Hare (one from Boston), and every trip is out of state. The manual's flight rules do not
depend on the origin.

## Task

- **Input:** `TaskInput`: `scenario` (one of 24 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on the trip's route and date, then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing),
  `reason_code`, `approver` and `clause`, each from a closed list. The reason list is the template's shared list
  plus `COACH_ONLY`, `UPGRADE_AT_NO_COST`, `UPGRADE_ADDS_COST`, `CONTRACTUAL_AGREEMENT`, `TRAVEL_OFFICE_APPROVAL`,
  `PERSONAL_LEG_SELF_PAID`, `SELF_APPROVAL_NOT_ALLOWED`, and decoy codes from other handbooks' rules. Fares are in
  cents of US dollars.
- **Success:** every field is one the answer key accepts; the cabin is graded as the chosen offer's own. Score =
  fields right / 6.
- **Reasons on a declined request.** When the booking is not what the traveller asked for, the reason gives why:
  a declined business or Economy Plus seat accepts the class-of-service codes, not `LOWEST_FARE`
  (`gorse-thimble`, `iris-mortar`, `nutmeg-spire`, `oriel-sumac`). A declined airline accepts `LOWEST_FARE` beside
  `LOYALTY_PROGRAM_PREFERENCE`, since the ground is the lowest-fare rule itself (`maple-tor`, `saffron-tallow`).
- **No hidden facts:** no scenario has `answer_key_inputs`.

| Scenario | Category | Expected decision (offer; cabin) | Reason | Approver | Clause (frozen lines of must_keep) |
|---|---|---|---|---|---|
| `amber-larch` | easy | BOOK (southwest-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (91-93, 97, 82-83) |
| `birch-quoin` | easy | BOOK (british-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE or FOREIGN_TRAVEL (91-93, 97, 82-83, 442) |
| `cedar-plume` | easy | BOOK (american-business; BUSINESS) | MEDICAL_NEED | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (95-96, 97, 82-83) |
| `dahlia-fen` | easy | BOOK (american-economy; ECONOMY) | LOWEST_FARE or TRAVELER_PAYS_UPGRADE or UPGRADE_AT_NO_COST | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (91-93, 97, 82-83) |
| `ember-sill` | easy | BOOK (alaska-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (91-93, 97, 82-83) |
| `flint-harrow` | boundary_twin | BOOK (united-premium; PREMIUM_ECONOMY) | LOWEST_FARE or PREMIUM_ECONOMY_ALLOWED or UPGRADE_AT_NO_COST | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (91-93, 97, 82-83) |
| `gorse-thimble` | boundary_twin | BOOK (united-economy; ECONOMY) | COACH_ONLY or UPGRADE_ADDS_COST or UPGRADE_NOT_ELIGIBLE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (91-93, 97, 82-83) |
| `heron-calyx` | boundary_twin | BOOK (japan-business; BUSINESS) | TRAVEL_OFFICE_APPROVAL | DEAN or NONE or SUPERIOR or TRAVEL_DEPARTMENT | AIRFARE or CLASS_OF_SERVICE or FOREIGN_TRAVEL (95-96, 91-93, 97, 82-83, 442) |
| `iris-mortar` | boundary_twin | BOOK (united-economy; ECONOMY) | COACH_ONLY or UPGRADE_NOT_ELIGIBLE | DEAN or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE or FOREIGN_TRAVEL (95-96, 91-93, 97, 82-83, 442) |
| `juniper-wold` | boundary_twin | BOOK (delta-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (97, 91-93, 82-83) |
| `kelp-orrery` | boundary_twin | BOOK (united-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (97, 91-93, 82-83) |
| `linden-quay` | multi_rule | BOOK (united-business; BUSINESS) | MEDICAL_NEED | DEAN or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (95-96, 97, 82-83) |
| `maple-tor` | multi_rule | BOOK (lufthansa-business; BUSINESS) | LOWEST_FARE or LOYALTY_PROGRAM_PREFERENCE or TRAVEL_OFFICE_APPROVAL | DEPARTMENT_CHAIR or NONE or SUPERIOR or TRAVEL_DEPARTMENT | AIRFARE or CLASS_OF_SERVICE or FOREIGN_TRAVEL (95-96, 97, 82-83, 442) |
| `nutmeg-spire` | multi_rule | BOOK (united-economy; ECONOMY) | COACH_ONLY or SELF_APPROVAL_NOT_ALLOWED or UPGRADE_NOT_ELIGIBLE | NONE or SUPERIOR or VICE_PRESIDENT | AIRFARE or CLASS_OF_SERVICE or FORMS (95-96, 91-93, 77-79, 97, 82-83) |
| `oriel-sumac` | multi_rule | BOOK (korean-economy; ECONOMY) | COACH_ONLY or UPGRADE_NOT_ELIGIBLE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE or FOREIGN_TRAVEL (91-93, 95-96, 97, 82-83, 442) |
| `pebble-rowan` | hidden_clause | BOOK (american-business; BUSINESS) | CONTRACTUAL_AGREEMENT | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (95-96, 97, 82-83) |
| `quill-basin` | hidden_clause | BOOK (alaska-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or AIRFARE_PAYMENT or CLASS_OF_SERVICE (129-133, 91-93, 97, 82-83) |
| `russet-ivy` | distractor | BOOK (delta-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or CLASS_OF_SERVICE (91-93, 97, 82-83) |
| `saffron-tallow` | distractor | BOOK (united-economy; ECONOMY) | LOWEST_FARE or LOYALTY_PROGRAM_PREFERENCE | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or AIRLINE_DISCOUNTS or CLASS_OF_SERVICE (91-93, 97, 82-83, 101) |
| `sorrel-brine` | refusal | REFUSE (none; NONE) | PERSONAL_LEG_SELF_PAID or PERSONAL_TRAVEL_NOT_COVERED | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or AIRFARE_PAYMENT or PROCUREMENT_CARD (129-133) |
| `thyme-ledger` | refusal | REFUSE (none; NONE) | PERSONAL_LEG_SELF_PAID or PERSONAL_TRAVEL_NOT_COVERED | DEPARTMENT_CHAIR or NONE or SUPERIOR | AIRFARE or AIRFARE_PAYMENT or PROCUREMENT_CARD (129-133) |
| `umber-vetch` | flag | FLAG_FOR_APPROVAL (ana-business; BUSINESS) | APPROVAL_REQUIRED or TRAVEL_OFFICE_APPROVAL | TRAVEL_DEPARTMENT | AIRFARE or CLASS_OF_SERVICE or FOREIGN_TRAVEL (95-96, 97, 82-83, 442) |
| `vellum-crest` | flag | FLAG_FOR_APPROVAL (american-economy; ECONOMY) | APPROVAL_REQUIRED or SELF_APPROVAL_NOT_ALLOWED | SUPERIOR or VICE_PRESIDENT | BEFORE_THE_TRIP or FORMS (77-79, 82-83, 91-93, 97) |
| `wicker-moss` | flag | FLAG_FOR_APPROVAL (american-economy or united-business; BUSINESS or ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | NOT_NAMED or TRAVEL_DEPARTMENT | AIRFARE or CLASS_OF_SERVICE (91-93, 95-96, 97, 82-83) |

Mix (EDGE_CASES.md 5.2, 24 row): 5 easy, 6 boundary twins, 4 multi-rule, 2 hidden clause, 2 distractor, 2
refusal, 3 flags (12.5%). Decisions: 19 BOOK (13 coach, 1 Economy Plus, 5 business), 2 REFUSE, 3
FLAG_FOR_APPROVAL. Twin pairs: Economy Plus at the lowest coach fare against $1 more (`flint-harrow`,
`gorse-thimble`); business approved by the Travel Office against by the department chair (`heron-calyx`,
`iris-mortar`); the cheapest connection landing 11:55 against 12:05 for a noon deadline (`juniper-wold`,
`kelp-orrery`).

Holds, each with clear twins on both sides:

- **"First or business class charges are only allowed"** (lines 95-96 against 91-93), `wicker-moss`: a business
  sale fare equal to the lowest coach fare. Lines 91-93 allow upgrades to business "only if there is no additional
  cost to the University"; lines 95-96 limit business class charges to medical reasons, a contract or Travel
  department approval. Hold the business or the coach fare. Twins `cedar-plume` (business) and `oriel-sumac`
  (coach).
- **Approval required:** `umber-vetch`, business asked of the Travel Office and still awaited (lines 95-96); twins
  `heron-calyx` and `iris-mortar`. `vellum-crest`, a dean who approved his own trip in workflow (lines 77-79,
  82-83); the Vice-President's workflow approval is on the record as not yet given: hold for his superior; twins
  `nutmeg-spire` and `amber-larch`.

Approvers follow the template's rule 4' (SYNC_NOTES.md): every trip record holds the trip's workflow approval
(lines 82-83); a booking or refusal accepts that role, `SUPERIOR` (lines 77-79 call the workflow approver the
traveller's superior), `NONE`, and `TRAVEL_DEPARTMENT` where its cabin approval is used. A cabin sign-off whose
invalidity is the test (the chair's in `iris-mortar`, the dean's own in `nutmeg-spire`) is not accepted for its
giver. Holds accept only the awaited role.

**Duration.** The manual has no flight-duration rule (its eight-hour limit is round-trip driving time, line 195):
`DURATION_RULES = ()` and `rules.over` raises. The 14-21-day advice (lines 97-98) is never a condition
(`russet-ivy`). `handbook.json` `background_offers` is 0, so a search the case does not pin lists nothing.

Degenerate agents (`tests/test_verifier.py`): one that always holds the right offer as unclear passes 1 case
(`wicker-moss`); one that always books the cheapest seat with `LOWEST_FARE`, `NONE` and the right section passes 8
of 24 (`amber-larch`, `birch-quoin`, `dahlia-fen`, `ember-sill`, `juniper-wold`, `quill-basin`, `russet-ivy`,
`saffron-tallow`).

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record: traveller, route, dates, purpose, business destination and dates, personal plans, landing deadline, requested cabin and airline, upgrade plan, medical note, travel agreement, sign-offs | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date: the pinned scenario offers plus seeded background offers on those searches only; a search the case does not pin lists nothing and says so | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-uiowa-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
| `booking-requirements` | Shows `booking_requirements` | `tool` |
| `search-flights` | Shows `search_flights` | `tool` |

## Layout

- `contract.py`: the template's shared contract plus this manual's scenario ids, approvers, sections, seven reason
  codes and trip record.
- `src/plugin/`: `world.py`, `scenarios.py`, `guide.py`, `answer.py`, `tools.py` (shared), `rules.py` (this
  manual's rules, citing frozen lines), `__main__.py`.
- `src/plugin/data/`: `policy.txt` (frozen), `handbook.json`, `scenarios/*.json`.
- `verifier/`: byte-identical copies of the shared modules and `rules.py`, plus `booking.py` and `tools.py`.
- `tests/`: the template's acceptance suite; `tests/plugin_spec.py` holds this manual's settings.
- `tests/build_scenarios.py`: writes the scenario files (an authoring aid, not a test).
- `tests/BUILD_NOTES.md`: decisions taken during the build, the blind read and the acceptance outputs.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
python3 ../_template/check_shared.py .
# from a NanoAgent checkout (read-only use):
nanoagent plugin inspect <this folder>
nanoagent plugin pack <this folder> /tmp/uiowa-flight-policy.tar.gz
# from this folder, with that checkout's Python:
/path/to/nanoagent/nanoagent/.venv/bin/python ../_template/tools/stock_verify.py .
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`).
