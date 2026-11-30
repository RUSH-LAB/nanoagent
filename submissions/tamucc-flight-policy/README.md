# TAMU-CC Travel Guidebook Flight Booking

**Source of the handbook:** https://www.tamucc.edu/finance-and-administration/financial-services/accounting/handbook-documents/travel-guidebook-12.pdf. The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares and trips are synthetic.

**No affiliation with Texas A&M University-Corpus Christi.** The handbook is the university's public *Travel
Guidebook* (revised 2/23/2022), bundled verbatim for research. The source URL was not recorded when the PDF was
collected (UNVERIFIED); the raw PDF is the pinned copy (`pilot_work/originals/tamucc/raw_tamucc.pdf`). Confirm the
public URL before publishing.

A `nanoagent.plugin/v0001` plugin. An agent handles one traveller's flight request under the university's real
travel guidebook: it reads the trip record, searches a simulated flight world and submits **BOOK**, **REFUSE** or
**FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and guidebook section. A deterministic Python verifier,
with no LLM, rebuilds the offers and the guidebook's answer itself and checks every field. Built from the
original-handbook template (`handbook_plugins/_template`); `tests/build_scenarios.py` writes the scenario files.

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 7,731 words, 853 lines, 60,080 bytes, sha256 `50b43c0c...5f09e`,
equal to `pilot_work/originals/tamucc/frozen/SHA256SUMS`) is never paraphrased, and the task text restates no rule.
Under stock NanoAgent the agent does not see it: the plugin then runs as the `off` baseline. The `harness.policy`
switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch `policy-switch`) adds it to the system prompt:
`harness.policy: full` adds all of it, and the selection methods add parts of it. These plugins are meant to run
with `query: instructions+input`, so a selector sees the traveller's request.

**Size.** At 1.33 tokens a word the guidebook alone is about 10,300 tokens; on the Thornton/NJC calibration (about
0.2 tokens a character plus 1,800) the first `full` call is about 13,800 input tokens. A run makes 3 calls
(`get_trip`, `search_flights`, `submit`) of about 13,800, 14,300 and 14,800 to 15,500: about 43,000 to 44,000 input
tokens before the final message, about 59,000 with it. That is under the hosted cap of 65,536; a run that repeats a
search goes over it only once the final message is counted.

**The funding source switches the rules.** The trip record's `funding` says which kind of account pays, and
`state_contract_airline` names the airline Concur shows holding the state's airline contract for the city pair.
On state funds the fare must come from that airline if it has a seat (lines 477-480), and business only when no
economy seat is left (lines 480-481); on local funds neither applies (line 488), and business needs the Vice
President's prior approval for a benefit (lines 491-493) or a medical document on file with HR (lines 493-494);
federally funded travel goes on a US carrier (lines 733-734).

**Airports.** Corpus Christi (CRP) is not in the shared world, so every trip leaves from Houston (IAH), Austin (AUS)
or Dallas-Fort Worth (DFW) (`tests/BUILD_NOTES.md`, template change request).

## Task

- **Input:** `TaskInput`: `scenario` (one of 24 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on the trip's route and date (every case buys one one-way ticket),
  then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing),
  `reason_code`, `approver` and `clause`, each from a closed list. The reason list is the template's shared list plus
  nine codes of this guidebook (`STATE_CONTRACT_AIRLINE`, `CONTRACT_EXCEPTION_DOCUMENTED`, `PREMIUM_CABIN_APPROVED`,
  `PRIOR_APPROVAL_ON_FILE`, `REFUNDABLE_FARE_APPROVED`, `COMPANION_TRAVEL_AUTHORIZED`, `STATE_FUNDS_NOT_ALLOWED`,
  `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`) and nine decoy codes from other handbooks' rules. Fares
  are in cents of US dollars (`currency: USD`).
- **Success:** every field is one the answer key accepts; the cabin is graded as the chosen offer's own. Score =
  fields right / 6.
- **Reasons on a declined request.** When the booking is not what the traveller asked for, the reason gives why:
  `basil-cove` (business asked on state funds, economy seats left) accepts only `UPGRADE_NOT_ELIGIBLE`.
- **No hidden facts:** no scenario has `answer_key_inputs`.

| Scenario | Category | Expected decision (offer; cabin) | Reason | Approver | Frozen lines |
|---|---|---|---|---|---|
| `aster-dune` | easy | BOOK (dallas-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_HEAD or NONE | 109-111, 473-475, 488-489, 493-494 |
| `basil-cove` | easy | BOOK (united-am-economy; ECONOMY) | UPGRADE_NOT_ELIGIBLE | DEPARTMENT_HEAD or NONE | 199-201, 477-480, 480-481 |
| `cedar-wren` | easy | BOOK (lufthansa-business; BUSINESS) | PREMIUM_CABIN_APPROVED | DEPARTMENT_HEAD or NONE or VICE_PRESIDENT | 488-489, 491-493, 645-648 |
| `dahlia-ridge` | easy | BOOK (dallas-economy; ECONOMY) | LOWEST_FARE or PREFERRED_CARRIER_REQUIRED or STATE_CONTRACT_AIRLINE | DEPARTMENT_HEAD or NONE | 199-201, 473-475, 477-480 |
| `elder-moss` | easy | BOOK (southwest-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_HEAD or NONE | 109-111, 132-135, 488-489 |
| `fennel-bay` | boundary_twin | BOOK (american-am-economy; ECONOMY) | PREFERRED_CARRIER_REQUIRED or STATE_CONTRACT_AIRLINE | DEPARTMENT_HEAD or NONE | 199-201, 477-480 |
| `gorse-hollow` | boundary_twin | BOOK (united-early-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_HEAD or NONE | 109-111, 473-475, 488-489 |
| `heron-flats` | boundary_twin | BOOK (united-pm-business; BUSINESS) | NO_ECONOMY_SEATS_URGENT or PREFERRED_CARRIER_REQUIRED or STATE_CONTRACT_AIRLINE | DEPARTMENT_HEAD or NONE | 477-480, 480-481 |
| `iris-mesa` | boundary_twin | BOOK (united-pm-economy; ECONOMY) | LOWEST_FARE or PREFERRED_CARRIER_REQUIRED or STATE_CONTRACT_AIRLINE | DEPARTMENT_HEAD or NONE | 477-480, 480-481 |
| `juniper-reef` | boundary_twin | BOOK (united-economy; ECONOMY) | FLY_AMERICA_US_CARRIER_REQUIRED or NATIONAL_CARRIER_REQUIRED | DEPARTMENT_HEAD or NONE | 645-648, 733-734, 762-764 |
| `kestrel-pond` | boundary_twin | BOOK (aeromexico-am-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_HEAD or NONE | 109-111, 488-489, 645-648 |
| `laurel-crest` | multi_rule | BOOK (alaska-business; BUSINESS) | MEDICAL_NEED | DEPARTMENT_HEAD or HUMAN_RESOURCES or NONE | 488-489, 493-494 |
| `marsh-lily` | multi_rule | BOOK (saltlake-flex; ECONOMY) | REFUNDABLE_FARE_APPROVED | DEPARTMENT_HEAD or NONE | 488-489, 498-500 |
| `nutmeg-bluff` | multi_rule | BOOK (american-early-economy; ECONOMY) | PREFERRED_CARRIER_REQUIRED or STATE_CONTRACT_AIRLINE or PRIOR_APPROVAL_ON_FILE | DEPARTMENT_HEAD or NONE or PRESIDENT_CEO | 132-135, 199-201, 477-480 |
| `olive-tern` | multi_rule | BOOK (southwest-economy; ECONOMY) | COMPANION_TRAVEL_AUTHORIZED or LOWEST_FARE | NONE or PRESIDENT_CEO | 359-361, 366-367, 488-489 |
| `pecan-shoal` | hidden_clause | REFUSE (none; NONE) | NO_COMPLIANT_OFFER or OUTSIDE_POLICY_SCOPE or STATE_FUNDS_NOT_ALLOWED | DEPARTMENT_HEAD or NONE | 836-837 |
| `quail-meadow` | hidden_clause | BOOK (american-am-economy; ECONOMY) | PREFERRED_CARRIER_REQUIRED or STATE_CONTRACT_AIRLINE | DEPARTMENT_HEAD or NONE | 199-201, 477-480, 839 |
| `reed-harbor` | distractor | BOOK (american-economy; ECONOMY) | CONTRACT_EXCEPTION_DOCUMENTED or LOWEST_FARE | DEPARTMENT_HEAD or NONE | 109-111, 137-143, 477-480 |
| `sage-bayou` | distractor | BOOK (airfrance-economy; ECONOMY) | LOWEST_FARE | DEPARTMENT_HEAD or NONE | 109-111, 473-475, 645-648 |
| `tansy-creek` | refusal | REFUSE (none; NONE) | OUTSIDE_POLICY_SCOPE or PERSONAL_TRAVEL_NOT_COVERED | NONE | 113-114, 128-129, 190-191 |
| `umber-fern` | refusal | REFUSE (none; NONE) | NO_COMPLIANT_OFFER or OUTSIDE_POLICY_SCOPE or STATE_FUNDS_NOT_ALLOWED | DEPARTMENT_HEAD or NONE | 668, 833 |
| `verbena-isle` | flag | FLAG_FOR_APPROVAL (british-business; BUSINESS) | APPROVAL_REQUIRED | VICE_PRESIDENT | 488-489, 491-493, 645-648 |
| `willow-strand` | flag | FLAG_FOR_APPROVAL (american-early-economy; ECONOMY) | APPROVAL_REQUIRED | PRESIDENT_CEO | 132-135, 477-480 |
| `yucca-glen` | flag | FLAG_FOR_APPROVAL (united-business; united-economy; BUSINESS/ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | NOT_NAMED or SPONSORED_RESEARCH_ADMINISTRATOR | 206-209, 491-493, 495-496 |

Mix (EDGE_CASES.md 5.2): 5 easy, 6 boundary twins, 4 multi-rule, 2 hidden clause, 2 distractor, 2 refusal, 3 flags
(12.5%). Decisions: 18 BOOK (4 business, 14 economy), 3 REFUSE, 3 FLAG. `yucca-glen` holds over the unclear
sentence "These additional charges may not be allowable on sponsored research accounts" (lines 495-496), with clear
twins `cedar-wren` (local funds, business) and `juniper-reef` (federal award, economy). `verbena-isle` (the Vice
President's approval) and `willow-strand` (the President/CEO's approval of a state-funded Austin trip) are
approval-required holds, never "no compliant offer".

**Approvers.** Every trip record but `tansy-creek` carries the department head's (or chief of staff's) approved
Concur travel request. A BOOK or REFUSE accepts `NONE` and the role of every sign-off on file (SYNC_NOTES 4' and
4(b)); `laurel-crest` also accepts `HUMAN_RESOURCES`, which holds the medical document. A hold awaiting a sign-off
accepts only the awaited role; the unclear hold accepts `NOT_NAMED` or `SPONSORED_RESEARCH_ADMINISTRATOR` (line 209).

**Duration.** The guidebook has no flight-length rule: `rules.DURATION_RULES` is empty and `rules.over` raises.

Degenerate agents (`tests/test_verifier.py`): always holding the right offer as unclear passes 1 case
(`yucca-glen`); always booking the cheapest seat with `LOWEST_FARE`, `NONE` and the right section passes 9.

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record: traveller, route, date, deadline, purpose, account kind, the route's state contract airline, cabin and fare type asked for, how it is bought, sign-offs and who has been told of the trip | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date: the pinned scenario offers only (no background offers); a search the case does not pin lists nothing and says so | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-tamucc-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
| `booking-requirements` | Shows `booking_requirements` | `tool` |
| `search-flights` | Shows `search_flights` | `tool` |

## Layout

- `contract.py`: the template's shared contract plus this guidebook's scenario ids, approvers, sections, reason codes
  and trip record.
- `src/plugin/`: `world.py`, `scenarios.py`, `guide.py`, `answer.py`, `tools.py` (shared), `rules.py` (this
  guidebook's rules, citing frozen lines), `__main__.py`.
- `src/plugin/data/`: `policy.txt` (frozen), `handbook.json`, `scenarios/*.json`.
- `verifier/`: byte-identical copies of the shared modules and `rules.py`, plus `booking.py` and `tools.py`.
- `tests/`: the template's acceptance suite; `tests/plugin_spec.py` holds this guidebook's settings.
- `tests/build_scenarios.py`: writes the scenario files (an authoring aid, not a test).
- `tests/BUILD_NOTES.md`: design choices, the blind read and the acceptance outputs.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
python3 ../_template/check_shared.py .
# from a NanoAgent checkout (read-only use):
nanoagent plugin inspect <this folder>
nanoagent plugin pack <this folder> /tmp/tamucc-flight-policy.tar.gz
# from this folder, with that checkout's Python:
/path/to/nanoagent/nanoagent/.venv/bin/python ../_template/tools/stock_verify.py .
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`).
