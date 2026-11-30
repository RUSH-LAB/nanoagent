# FTR City Pair Fare Selection

**No affiliation with the U.S. General Services Administration (GSA) or the U.S. Government.**

A `nanoagent.plugin/v0001` plugin. An agent prices one federal trip under a toy handbook paraphrased
from the Federal Travel Regulation (41 CFR 301-10 and 301-11, current eCFR numbering) and the GSA City
Pair Program. It reads the trip request, looks the route up in a dated snapshot of real FY2027 City
Pair awards, and submits a typed answer: contract or non-contract fare, carrier, fare type, fare, the
cabin ceiling, and the M&IE total. A deterministic Python verifier, with no LLM, checks the answer
against an oracle that it computes itself.

## Task

- **Input:** `ScenarioInput` with a single field, `scenario`, which names one of twenty-two bundled trip
  requests, for example `{"scenario": "chicago-review"}`.
- **Tools:** the agent calls `get_trip_request`, then `lookup_city_pair`, then `submit`. This is three
  of the six hosted steps (two when the traveler is not eligible).
- **Output:** `FtrBookingOutput`, with these fields:
  - `decision`: `use_contract_fare`, `use_non_contract_fare` or `not_eligible`;
  - `carrier`: a two-letter carrier code, or null;
  - `fare_type`: `_CA`, `YCA`, `_CP`, `_CB` or `non_contract`, or null;
  - `fare_cents`: the one-way outbound fare in integer USD cents;
  - `max_authorizable_cabin`: economy, premium_economy or business, or null;
  - `mie_total_cents`: integer USD cents, or null for an OCONUS location.
- **Success:** `valid` when the answer equals the one answer that the handbook's rules allow; `score` in
  [0, 1] gives partial credit for the fare, the cabin ceiling and the M&IE (see Verifier).

The handbook is `src/plugin/data/handbook.md`. It is also the task's `instructions` in `nanoagent.yaml`,
and a test keeps the two identical. It has the paraphrased in-scope rules, the "Clarifications (toy
rules)" C1–C10, the rules not in scope, and the step plan.

Each scenario sets one trap, and the sharpest thresholds come in pairs that straddle the rule by one
minute or one cent: 480 and 481 scheduled minutes, 840 and 841, 720 and 721 minutes of travel status, a
public fare one cent under and exactly at the contract fare. Fares are real FY2027 awards; travelers,
flights and the public fare offers (Sagebrush Air) are fictional.

| Scenario | Trap | Correct answer |
|---|---|---|
| `chicago-review` | ORD→DCA is keyed `DCA-ORD`; UA has no _CA (CSV 0) though _CA seats are "available"; BWI is $4 cheaper | UA YCA 11200, economy, M&IE 23000 |
| `atlanta-site-visit` | The traveler asks for the flexible YCA; ATL-BWI's _CA is $68 | DL _CA 20300, economy, M&IE 13800 |
| `atlanta-hill-briefing` | _CA seats sold out | DL YCA 40500, economy, M&IE 13800 |
| `boston-modernization-lead` | A contractor, "approved" by the contracting officer | not_eligible |
| `boston-records-conference` | DC Courts are the carve-out; the traveler thinks she is excluded; BWI is $2 cheaper | AA _CA 8200, economy, M&IE 32200 |
| `boston-climate-meeting` | DC government employee | not_eligible |
| `london-briefing` | Scheduled exactly 480 min with a JFK connection; business requested; city codes LON-WAS | AA _CA 22800, economy, M&IE null |
| `london-standards-meeting` | Its twin at 481 min: in excess of eight hours, so premium economy (the lower of business and the ceiling) | AA _CP 190000, premium_economy, M&IE null |
| `frankfurt-consultation` | 490 min: premium economy, not the requested business | UA _CP 450000, premium_economy |
| `tokyo-negotiation` | No single flight is over 14 h, but 950 scheduled min with the stop is | UA _CB 473900, business |
| `tokyo-fisheries-talks` | 841 scheduled min: one minute more than 14 h, though the Pacific leg is 661 | UA _CB 473900, business |
| `tokyo-standards-session` | Its twin at exactly 840 min: premium-economy ceiling, but TYO-WAS has no _CP, so step down | UA _CA 112700, premium_economy ceiling |
| `catania-port-visit` | Two ATL-CTA awards; UA's cheaper one expired on 10/20; DL has no _CP, so step down | DL _CA 70900, premium_economy ceiling |
| `honolulu-reef-survey` | Hawaii is OCONUS but the trip is domestic: airport codes DCA-HNL (there is no WAS-HNL); 750 min via LAX gives a premium-economy ceiling, AA has no _CP; BWI-HNL is cheaper; no M&IE rate | AA _CA 22700, premium_economy ceiling, M&IE null |
| `boulder-instrument-review` | 780 min same-day trip at Boulder's $80 rate | UA _CA 21600, M&IE 6000 |
| `boulder-calibration-check` | Exactly 720 min of travel status | UA _CA 21600, M&IE 0 |
| `boulder-sensor-audit` | Its twin at 721 min: more than 12 hours, 75% of Boulder's $80 | UA _CA 21600, M&IE 6000 |
| `denver-water-workshop` | A cheaper unrestricted public fare; the traveler prefers United | SG non_contract 9600, M&IE 23000 |
| `denver-survey-meeting` | The cheaper fare is government-only (YDG-type) | UA YCA 11700, M&IE 13800 |
| `denver-basin-briefing` | The public fare equals the contract YCA ($117): equal is not lower | UA YCA 11700, M&IE 6900 |
| `denver-forecast-exchange` | A $96 offer whose schedule adds $21 of trip costs: 9600 + 2100 = 11700 is not lower than 11700 | UA YCA 11700, M&IE 41400 |
| `denver-aquifer-panel` | Its twin one cent under: 9600 + 2099 = 11699 < 11700, so the offer applies despite the traveler's preference | SG non_contract 9600, M&IE 50600 |

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_trip_request` | Returns a scenario's trip request: the traveler's words, the traveler and employer type, both endpoints (airport code, city code, country, CONUS flag), travel date, requested cabin, flights, scheduled journey minutes, _CA seat availability, any public fare offer, and the per diem facts | `src/plugin/trip.py` |
| `lookup_city_pair` | Looks a route up in the bundled FY2027 snapshot in either direction and returns a typed record: `contract_pair` with every award row (fares in cents, null when not awarded, ISO dates), or `not_a_contract_pair` with none. It applies no policy | `src/plugin/city_pair.py` |
| `compute_federal_booking` | The answer key: the oracle (`rules.oracle`) over the bundled fixtures. It is the task's `reference`, never shown to the agent | `src/plugin/reference.py` |

The lookup is an exact dictionary lookup on a normalized route key, behind one function (`world.lookup`)
that the tool and the verifier both call.

### Tasks

| Task | Does | Runner |
|---|---|---|
| `book-federal-fare` | Chooses the federal contract or non-contract fare, the cabin ceiling and the M&IE total under the toy FTR handbook | `agent`, with `get_trip_request` and `lookup_city_pair`; reference `compute_federal_booking` |

## Environment

- Offline and self-contained: `hosts: []`, an empty `.env`, `write: []`, and no clock.
- Fixtures are in `src/plugin/data/`:
  - `city_pairs.json`: 26 rows of GSA's FY2027 awards CSV (`https://www.gsa.gov/system/files/awards_2027.csv`, downloaded 2026-11-02, sha256 `d94f1c71…bca21`, 17,403 rows in all), with all 24 columns verbatim, chosen for the scenarios plus distractors. It is cut by `src/plugin/tools_dev/snapshot.py`;
  - `per_diem.json`: FY2027 M&IE rates for the scenarios' CONUS locations (GSA per diem API), and the OCONUS locations (London, Frankfurt, Tokyo, Catania, Honolulu) with no rate;
  - `airports.json`: airport and IATA city codes, country and CONUS flag;
  - `scenarios/<id>.json`: facts only, never an answer. `request_text` is flavour; every fact it mentions is also a typed field. They are written by `src/plugin/tools_dev/scenarios.py`, which derives UTC stamps, in-air, scheduled and travel-status minutes with `zoneinfo`; a test checks it still reproduces the files byte for byte.
- `src/plugin/world.py` (fixture loading, dates, the cabin ladder, the route key and lookup) and the oracle `src/plugin/rules.py` are vendored byte-identical into `verifier/`.
- Python 3.12 or later, with dependencies pinned by `uv.lock`.

## Verifier

`verifier/booking.py` reads the fixtures through `Path(__file__)`, computes the oracle with the shared
`rules.py`, and checks the submission in four ordered stages. Each check has a stable reason code. The
message names the first failing check with its numbers, and later stages are skipped.

1. **Answer key:** `reference-matches-oracle`.
2. **Referential integrity:** `carrier-known` (a contract carrier holds an award on the trip's route; a non-contract carrier sells the offer).
3. **Internal consistency:**
   - `fields-match-decision`
   - `fare-matches-award` (the fare is a real fare of that carrier and type on the route)
   - `cabin-within-ceiling`
   - `mie-in-range`
4. **Decision against the oracle:**
   - `decision-correct`
   - `cabin-ceiling-correct`
   - `award-in-effect`
   - `fare-type-correct`
   - `fare-correct`
   - `mie-correct`

`valid` is strict: true only when every constraint holds. `score` is partial credit in [0, 1] for how much
of a coherent, eligible answer is right, and `details.score_parts` shows it by part:

| Part | Weight | Earned when |
|---|---|---|
| fare | 0.6 | `decision`, `carrier`, `fare_type` and `fare_cents` are the oracle's. 0.25 instead for a fare of the award in effect of the wrong type (YCA for _CA, _CA where _CP applies), or for the wrong C8 call in either direction (the contract fare where the offer applies, or the offer where it does not) |
| cabin | 0.1 | `max_authorizable_cabin` is the oracle's (and the booked cabin is within it) |
| mie | 0.3 | `mie_total_cents` is the oracle's, null included (the right answer at an OCONUS location), and within range |

Nothing is earned when the answer is incoherent or in the wrong world: an unknown carrier (the integrity
failure caps the score at 0), fields that disagree with the decision, a fare that is not a fare of this
route, or an eligibility call on the wrong side of C2 (a `not_eligible` answer for an eligible traveler, or
a priced one for an ineligible traveler). A wrong value scores the same whichever way it is wrong, and
lazy, empty and other-scenario answers stay at or near 0, except that an answer copied from another
scenario may carry a coincidentally shared M&IE total (0.3) or, on the same City Pair, the right award
(`tests/test_score.py` pins these bounds). `details` also holds every constraint and the expected answer
as plain JSON. `fare-correct` is a backstop: with exactly one award in effect per trip,
the earlier checks already force the oracle's carrier and fare, so it only ever fails alongside one of
them (a test pins this). Shape errors (wrong type, unknown Enum value, missing or extra field,
`null` for a required field) never reach the verifier: NanoAgent's `build_output` refuses them first.
The verifier is pure stdlib and never raises; an unexpected value becomes a `verifier-error` verdict.
Tool outputs are also checked against the fixtures (`verify_output`).
The verifier judges the submitted output alone: NanoAgent gives it no record of the agent's tool calls
(`write: []`, and the task runner stages nothing into the workspace), so it cannot tell a looked-up answer
from a memorised one; the tool outputs themselves are checked on every call.

## Validation

`tests/` covers the brief's whole test matrix:

- correct, incorrect, missing and malformed outputs, with malformed cases as `build_output` rejections;
- boundaries at 480/481 and 840/841 scheduled minutes, 720/721 and 1439/1440 travel-status minutes, award dates at both ends and in GSA's one-day gap, an offer one cent below, equal to and above the contract fare, and the added-cost total at the limit; the 480/481, 840/841, 720/721 and equal-fare and added-cost pairs are also bundled scenarios the agent faces;
- partial credit (`tests/test_score.py`): hand-computed scores for every kind of partly right answer, symmetry in either direction, and the lazy, empty and other-scenario bounds;
- the step-down when an award has no fare in the cabin, the lower of requested and ceiling, and a request for first class;
- consistency and uniqueness (exactly one award in effect per trip);
- oracle == the hand-written `tests/cases/<scenario>.json` for every scenario;
- the `rules.py` and `world.py` identity checks, handbook == `instructions`, the snapshot's verbatim columns and spot-checked values;
- scenario integrity recomputed with `zoneinfo`, and generator reproducibility;
- route keys in either order, including a real FY2027 row that breaks GSA's alphabetical rule (ORD-DJT);
- tool-output size (under about 1k tokens) and a real MCP server round trip;
- the brief's §11 cross-policy row for the FTR: 360+90+420 = 870 scheduled minutes, OCONUS, gives business;
- a scripted, no-LLM end-to-end run per scenario: an agent written from the handbook alone follows the step plan, its gold answer passes, and broken answers fail with the expected reason code; every reason code but two occurs as some scenario's broken variant (`reference-matches-oracle` is the plugin's self-check, and `fare-correct` is a backstop that never fails first);
- structured input and output (`tests/test_contract.py`), and `request_text` is flavour only (same answer with it blanked).

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, the book-federal-fare task and its handbook instructions
├── contract.py      # typed inputs and outputs of every tool and the task (Enums, int cents)
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # MCP server (__main__.py), tools, world.py (fixtures, lookup), rules.py (oracle)
│   ├── data/        # handbook.md, city_pairs.json, per_diem.json, airports.json, scenarios/
│   └── tools_dev/   # snapshot.py (cuts the CSV) and scenarios.py (writes the scenarios); development only
├── tests/           # verifier matrix, oracle cases, scripted agent, rules, tools, fixtures, contract
├── ui/              # renderers.js and renderers.css: outputs drawn from their JSON Schema
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: booking.py (task), trip_request.py, city_pair.py, rules.py, world.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv run python -m plugin.tools_dev.scenarios            # rewrite the scenarios; the tests then check them
uv run python -m plugin.tools_dev.snapshot awards_2027.csv   # re-cut the snapshot from GSA's CSV
```

To run the agent, use `nanoagent plugin agent config=agent.yaml home=<run folder>` with `arguments` set
to a JSON file such as `{"scenario": "tokyo-negotiation"}`. It needs `OPENROUTER_API_KEY` in the
environment, not in this repo.
