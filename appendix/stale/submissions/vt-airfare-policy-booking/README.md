# VT Airfare Policy Booking

**No affiliation with Virginia Tech.**

A `nanoagent.plugin/v0001` plugin. An agent books one trip for a Virginia Tech traveler under a toy
handbook paraphrased from Virginia Tech Procedure 20335e (Air Transportation). It reads the trip
request, searches a fixed flight inventory, and submits a typed booking. A deterministic Python
verifier, with no LLM, checks the booking against an oracle that it computes itself.

## Task

- **Input:** `ScenarioInput` with a single field, `scenario`, which names one of thirteen bundled trip
  requests, for example `{"scenario": "tokyo-meeting"}`.
- **Tools:** the agent calls `get_trip_request`, then `search_from_airports`, then `submit`. This is
  three of the six hosted steps.
- **Output:** `VtBookingOutput`, with these fields:
  - `decision`: `book` or `needs_exception`;
  - `itinerary_id`;
  - `cabin`: economy, premium_economy or business, or null;
  - `reimbursable_amount_cents`: an integer number of USD cents;
  - `required_documents`;
  - `disallowed_items`.
- **Success:** the booking equals the one booking that the handbook's rules allow.

The handbook is `src/plugin/data/handbook.md`. It is also the task's `instructions` in `nanoagent.yaml`, and a test keeps the two identical. It has the paraphrased in-scope rules, the "Clarifications (toy rules)" C1–C13, the rules not in scope, and the step plan.

Each scenario sets one trap. Every trip offers 3 to 7 itineraries from the listed airports (and 1 or 2 cheaper
ones from ATL or BWI, which are not listed), from several origins, so the search and the ranking matter:

| Scenario | Trap | Correct booking |
|---|---|---|
| `austin-conference` | The cheapest flights leave ATL and BWI, which are not listed airports. Three listed fares tie at $243.10. | `I704` (UA 1837 from IAD, earliest arrival), economy, 24310 |
| `tokyo-meeting` | Only the UA nonstop (840 min, lands 120 min before the meeting) and its dearer ROA connection land within 3 h. The cheaper Chicago connection lands 181 min before; NH lands 250 min before. | `I915`, business, 612400 |
| `honolulu-presentation` | Every listed itinerary is two legs under 480 min each (about 12 h combined). Legs never combine. The 590-min Delta nonstop leaves ATL. | `I846`, economy, 87420 |
| `munich-workshop` | The nonstop is exactly 480 min, which does not qualify (twin of Paris). | `I409`, economy, 88760 |
| `paris-colloquium` | The nonstop is 481 min, which qualifies (twin of Munich). Air France is cheaper but 475 min. | `I525`, premium_economy, 172400 |
| `zurich-seminar` | The nonstop is 485 min, which qualifies. The traveler asked for first class. The same flight is sold dearer under a UA number. | `I467`, premium_economy, 171880; first_class disallowed |
| `seoul-lab-visit` | UA lands exactly 180 min before the meeting (within 3 h); the cheaper KE business fare lands 181 min before (not within). | `I481`, business, 618000 |
| `frankfurt-collaborator` | Federal funds: a UA code-share operated by LH complies; the cheaper Condor and LH flights do not; a complying Delta flight leaves ATL. | `I509`, economy, 104220 |
| `doha-field-researcher` | Federal funds, and no listed itinerary complies (the complying Delta flight leaves ATL). | `I392`, economy, 116800; Fly America exception form |
| `lisbon-field-school` | Departure exactly 90 days after booking: allowed (twin of Dublin). Federal funds: the UA code-share on TAP complies; TAP's own flight does not. | `I876`, economy, 86900 |
| `san-diego-educator` | Business plus personal days, insurance, a $45 seat and 2 bags. ATL and BWI are cheaper but not listed. | `I374`, economy, 41230 (the comparison fare); cost comparison and bag justification; insurance and seat disallowed |
| `dublin-manuscript-study` | Departure 91 days after booking: one day too early (twin of Lisbon). | `needs_exception` |
| `london-research-visit` | Departure 95 days after booking. | `needs_exception` |

Three boundary pairs are therefore faced by the agent, not only by the unit tests: 480 vs 481 in-air minutes
(Munich, Paris), a meeting 180 vs 181 minutes after landing (Seoul, and Tokyo's Chicago connection), and 90 vs 91
days before departure (Lisbon, Dublin). The 600 vs 601 minute line for business lives only in `tests/test_rules.py`:
no realistic route from the listed airports has a single flight of ten hours with a cheaper alternative of exactly ten.

### Deliberate toy readings

Three clarifications cut against an "efficient" agent on purpose, and the handbook labels each:

- **C5** makes the seven-airport list exhaustive and bans any other departure "however cheap", where the real
  policy allows another airport with a cost comparison.
- **C7** books the highest cabin the traveler is entitled to (business at $6,124 over economy at $1,420 in Tokyo),
  where VT itself only says "efforts should be made" to get the lowest fare.
- **C12** reimburses the lower of the ticket and the business-only comparison fare, where the real text reimburses
  "the amount reflected on the cost comparison"; rule 12 now paraphrases the source faithfully and C12 holds the
  toy reading.

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_trip_request` | Returns a scenario's trip request: the traveler's words, traveler, destination, dates, meeting time, requested cabin, funding, personal days, comparison fare, bags and extras | `src/plugin/trip.py` |
| `search_from_airports` | Lists every itinerary from any of several airports to a destination on a date, with segments, in-air minutes, the UTC arrival, fares per cabin and carrier flags. It applies no policy | `src/plugin/search.py` |
| `compute_compliant_booking` | The answer key: the oracle (`rules.oracle`) over the bundled fixtures. It is the task's `reference`, never shown to the agent | `src/plugin/reference.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `book-vt-trip` | Books a Virginia Tech trip that complies with the toy air-travel handbook | `agent`, with `get_trip_request` and `search_from_airports`; reference `compute_compliant_booking` |

## Environment

- Offline and self-contained. It uses `hosts: []`, an empty `.env`, and `write: []`, and has no clock. "Today" is each scenario's `booking_date`.
- Fixtures are in `src/plugin/data/`:
  - `airports.json`
  - `carriers.json`
  - `segments.json`, with local times, UTC times and `in_air_minutes` all precomputed
  - `itineraries.json`
  - `travelers.json`
  - `scenarios/<id>.json`, which holds facts only and never an answer; `request_text` is flavour, and every fact it mentions is also a typed field
- Fixtures come from the seeded generator `src/plugin/tools_dev/generate.py`, which builds on `tools_dev/worldgen.py`. A test checks that the generator still reproduces the committed files byte for byte. The seed only scatters the itinerary ids.
- The shared core is `src/plugin/world.py`. It holds the fixture schema and loader, the cabin ladder, date and minute arithmetic, the search, and the tool views. It is vendored byte-identical into `verifier/world.py`. The VT oracle `rules.py` is likewise byte-identical in `src/plugin/` and `verifier/`.
- Python 3.12 or later, with dependencies pinned by `uv.lock`.

## Verifier

`verifier/booking.py` reads the fixtures through `Path(__file__)`, computes the oracle with the shared `rules.py`, and checks the submission in five ordered stages. Each check has a stable reason code. The message names the first failing check, and later stages are skipped.

1. **Answer key:** `reference-matches-oracle`. The pinned reference must equal the verifier's own oracle.
2. **Referential integrity:**
   - `itinerary-exists`
   - `itinerary-serves-request`
3. **Internal consistency:**
   - `fields-match-decision`
   - `cabin-is-sold`
   - `amount-within-fare`
   - `documents-unique`
   - `disallowed-unique`
4. **Decision against the oracle:**
   - `decision-correct`
   - `departs-listed-airport`
   - `fly-america-compliant`
   - `cabin-correct`
   - `itinerary-correct`
   - `amount-correct`
5. **Documents and disallowed items:**
   - `documents-correct`
   - `disallowed-correct`

Stages 2 to 4 run only when stages 0 and 1 hold; after that every constraint is checked, so a failed consistency
check never hides whether the cabin or the itinerary was right.

How it scores (`valid` is strict: true only when every constraint holds):

- Lists are compared as sets, but repeats are refused.
- **Partial credit** adds up the parts of the booking that equal the oracle's: itinerary 0.40, cabin 0.20,
  reimbursable amount 0.20, required documents 0.10, disallowed items 0.10 (each list all or nothing). A part
  earns its credit only when it is also internally consistent: a cabin the itinerary does not sell, an amount
  outside (0, fare] or a repeated list entry forfeits it. A cent over and a cent under cost the same 0.20.
- **Zero** when the itinerary is unknown or serves another trip, when the fields contradict the decision (a
  "booking" that names no itinerary, or a `needs_exception` that books something), or when the decision is
  wrong. So an empty, lazy or other-scenario answer scores 0, and an integrity failure caps the score at 0.
- The score is 1.0 exactly when the booking is valid. An itinerary from an unlisted airport, or a non-complying
  one under Fly America, is never the oracle's, so it forfeits the itinerary credit (at most 0.6).
- `details` holds every constraint, the expected booking and the credit earned per part, as plain JSON.
- Shape errors never reach the verifier, because NanoAgent's `build_output` refuses them first. These include a wrong type, an unknown Enum value, a missing or extra field, and `null` for a required field.
- The verifier is pure stdlib and never raises. An unexpected value becomes a `verifier-error` verdict.
- Tool outputs are also checked against the fixtures (`verify_output`).

## Validation

`tests/` (350 tests) covers this matrix:

- correct, incorrect, missing and malformed outputs, with malformed cases as `build_output` rejections;
- boundaries at 480/481 and 600/601 minutes, at a meeting gap of −1/0/180/181 minutes, at 90/91 days, and at both tie-breaks, plus a check that the bundled scenarios straddle 480/481, 180/181 and 90/91;
- partial credit per part, symmetric for over and under, zero for empty, lazy, contradictory and other-trip answers, and equal to 1.0 exactly when the booking is valid (swept over every single-field change of each gold answer to a value seen in any case);
- consistency and uniqueness;
- oracle == the hand-written `tests/cases/<scenario>.json` for every scenario;
- the `rules.py` and `world.py` identity checks;
- handbook == `instructions`;
- fixture integrity, recomputing UTC times with `zoneinfo`;
- generator reproducibility;
- tool-output size, kept under about 1k tokens, with at least three candidates from at least two listed airports per trip;
- the cross-policy sanity row for VT, where legs of 360 and 420 in-air minutes with a 90-minute layover give economy;
- a real MCP server round trip;
- a scripted, no-LLM end-to-end run per scenario: an agent written from the handbook alone follows the step plan, its gold answer passes, and broken answers fail with the expected reason code;
- structured input and output (`tests/test_contract.py`): every contract field is typed and described with its unit, format and null meaning; every policy fact (dates, meeting time, funding, requested cabin, extras, bags, base point, personal days, comparison fare) is a typed field; the graded output holds only Enums, ints and an inventory id; and `request_text` is flavour only, since the oracle and the scripted agent give the same answer with it blanked out;
- the day-boundary edges: search by the origin's local date across midnight UTC, the meeting window across midnight UTC, a meeting before landing (negative gap), the 90-day window across a leap day;
- Fly America judged segment by segment on the marketing carrier (a US-sold code-share on foreign metal complies; one foreign-sold leg does not);
- the verifier returns a failed verdict, and never raises, for an unknown task or tool id;
- scenario ids carry no answer term, boundary number or informal rule term (`tests/test_scenario_ids.py`).

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, the book-vt-trip task and its handbook instructions
├── contract.py      # typed inputs and outputs of every tool and the task (Enums, int cents)
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # MCP server (__main__.py), tools, world.py (shared core), rules.py (oracle), fixtures
│   ├── data/        # handbook.md, the fixture JSON files and scenarios/
│   └── tools_dev/   # the seeded fixture generator (development only)
├── tests/           # verifier matrix, oracle cases, scripted agent, tools, fixtures, contract, scenario ids
├── ui/              # renderers.js (export default {}) and an empty renderers.css: no custom renderer, outputs are drawn from their JSON Schema
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: booking.py (task), trip_request.py, search.py, rules.py, world.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv run python -m plugin.tools_dev.generate   # rewrite the fixtures; the tests then check them
```

To run the agent, use `nanoagent plugin agent config=agent.yaml home=<run folder>` with `arguments` set to a JSON file such as `{"scenario": "tokyo-meeting"}`. It needs `OPENROUTER_API_KEY` in the environment, not in this repo.
