# AIIB Delegation Entitlement

**No affiliation with the Asian Infrastructure Investment Bank (AIIB).**

A `nanoagent.plugin/v0001` plugin. An agent works out, for every traveler in one delegation of a
fictional multilateral bank, the cabin they are entitled to, whether their requested cabin is an
upgrade (and who must authorize it and who pays), and who must approve the trip. The rules come from a
toy handbook paraphrased from the Asian Infrastructure Investment Bank's Directive on Official Travel
(ILF-2024-005, effective December 6, 2024). A deterministic Python verifier, with no LLM, checks every
traveler against an oracle that it computes itself.

## Task

- **Input:** `ScenarioInput` with a single field, `scenario`, which names one of ten bundled
  delegations, for example `{"scenario": "hanoi-grid-mission"}`.
- **Tools:** the agent calls `get_trip_request`, then `get_itineraries` with every itinerary id of the
  delegation, then `submit`. This is three of the six hosted steps.
- **Output:** `DelegationOutput`, a list `travelers` of `TravelerEntitlement`, one per traveler:
  - `traveler_id`;
  - `entitled_cabin`: `economy` or `business`;
  - `requested_cabin_allowed`: the request is at or below the entitlement;
  - `upgrade_levels`: ladder steps (economy < business < first) above the entitlement, floored at 0;
  - `upgrade_approver_role`: `TAA_WITH_BU_HEAD` or null;
  - `funding_restriction`: `TRAVELER_PAYS_DIFFERENTIAL` or null;
  - `cost_differential_cents`: the requested cabin's fare minus the entitled cabin's on the traveler's own
    itinerary, in integer cents, or null when there is no upgrade;
  - `pre_trip_approver_id`: the Travel Approving Authority's person id;
  - `budget_holder_approver_id`: the planning unit's Budget Holder for cross-unit travel, or null.
- **Success:** exactly the delegation's travelers, each once, every field equal to the handbook's answer.

The handbook is `src/plugin/data/handbook.md`. It is also the task's `instructions` in `nanoagent.yaml`,
and a test keeps the two identical. It has the paraphrased rules (s. 3.2, 3.7, 4.1.1, 4.1.2, 4.1.6,
5.2.1, 5.2.2, 5.2.6, 5.2.8), the "Clarifications (toy rules)" C1–C11, the rules not in scope, and the
step plan. Two facts are inferred, not given: whether a supervisor is of Manager grade (from the grade ladder
C7 states; there is no flag) and the cost differential (from the itinerary's fares). Every fact the answer depends on is a typed field; `request_text` and `mission` are flavour
and distractors only, and a test proves the answer is unchanged when they are blanked.

| Scenario | Story and traps | Correct entries (cabin, upgrade and differential in cents, TAA, Budget Holder) |
|---|---|---|
| `hanoi-grid-mission` | 239-min nonstop vs 150+90 = 240 via Nanning; Chloe cites a colleague's business seat; her supervisor is below Manager; Leo is from Strategy | P7623 economy, P7509; P7744 business, P7623; P7871 economy +1 (87600, traveler pays), P7623 (walk-up); P7755 economy, P7512, BH P7588 |
| `jakarta-toll-road-signing` | 425-min nonstop; two VPs approved by the President; first class "offered by the host"; a DG asks for economy | P7315 business, P7001, BH P7588; P7342 business +1 (283500), P7001, BH P7588; P7509 business (economy request allowed), P7315; P7701 business, P7420, BH P7588 |
| `tashkent-delegation` | 360-min nonstop; two training participants, one citing the four-hour rule; the organiser is on mission | P7612 business, P7545; P7790 economy, P7633, BH P7612; P7760 economy +1 (120200), P7601, BH P7612 |
| `seoul-cofinancing-roundtable` | 125-min nonstop; the CRO (ExCo) flies business; the Corporate Secretary reports to the President but is not ExCo; 80+85 = 165 in air but 315 door to door | P7433 business, P7001; P7466 economy +1 (59200), P7001, BH P7433; P7640 economy +1 (55800, his own connection's fares), P7433 |
| `ulaanbaatar-delegation` | 145-min nonstop; the CEIU head and General Counsel fly business anyway; first class two levels up | P7451 business, P7001; P7420 business, P7001, BH P7633; P7633 economy +2 (156500), P7451; P7782 economy, P7650, BH P7633 |
| `london-green-bond-launch` | The brief's §11 itinerary: 360 + 420 = 780 in air, the 90-minute layover not counted; "each leg is under eight hours" | everyone business; P7601→P7530; P7760→P7601; P7765→P7601 (walk-up); P7782→P7650, BH P7601 |
| `dhaka-flood-resilience-mission` | 190 + 115 = 305 via Kunming, each leg under four hours | everyone business; P7744→P7623; P7871→P7623 (walk-up); P7755→P7512, BH P7588 |
| `osaka-investor-roadshow` | The Hanoi pair the other way round: a 240-min nonstop is business, 75+164 = 239 via Dalian is economy despite 434 min door to door; the Treasurer's DG grade and headship grant nothing; Yiming's supervisor is below Manager | P7530 economy +1 (75800), P7368; P7760 business, P7601; P7765 business (economy allowed), P7601 (walk-up); P7650 economy +1 (75800), P7540, BH P7601 |
| `manila-safeguards-week` | A Vice President enrolled as a training participant keeps business (C3a before C3b); a participant on exactly 240 min is economy (training beats the threshold) while the facilitator on the same flight is business; Arjun flies 135 min from the Hong Kong office; HR's Budget Holder travels | P7368 business, P7001, BH P7612; P7640 economy +1 (95300), P7433, BH P7612; P7612 business, P7545; P7701 economy, P7420, BH P7612; P7812 economy, P7588, BH P7612 |
| `singapore-port-appraisal` | 385-min nonstop; the DG asks for first "since the Bank pays anyway" (+1 from business, traveler pays); Arjun's own 235-min flight from Hong Kong is economy on the same mission; Chloe's supervisor is below Manager; Nadia is from Communications | P7509 business +1 (219600), P7315; P7812 economy +1 (82100), P7588; P7871 business, P7623 (walk-up); P7782 business (economy allowed), P7650, BH P7588 |

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_trip_request` | Returns a scenario's delegation (each traveler's purpose, requested cabin and itinerary id), the planning unit, the org chart from the travelers up to the President (grade, unit, reports_to, senior role; no Manager-grade flag) and those units' heads and Budget Holders | `src/plugin/trip.py` |
| `get_itineraries` | Looks up itineraries by id, in the order asked: each flight's in-air minutes and local times, the layovers, the elapsed time and the economy, business and first fares in cents (null first when not sold). It applies no policy | `src/plugin/itineraries.py` |
| `compute_delegation_entitlements` | The answer key: the oracle (`rules.oracle`) over the bundled fixtures. It is the task's `reference`, never shown to the agent | `src/plugin/reference.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `entitle-aiib-delegation` | Works out each delegation member's cabin entitlement, upgrade approval and trip approvers | `agent`, with `get_trip_request` and `get_itineraries`; reference `compute_delegation_entitlements` |

## Environment

- Offline and self-contained: `hosts: []`, an empty `.env`, `write: []`, no clock ("today" is each
  scenario's `request_date`).
- Fixtures in `src/plugin/data/`: `airports.json`, `carriers.json`, `segments.json` (local and UTC
  times and `in_air_minutes` precomputed), `itineraries.json` (15 itineraries from Beijing and Hong Kong,
  with `fares_cents`), `travelers.json` (each person's base: Beijing, or Hong Kong for posted staff),
  `people.json` and `units.json` (the fictional org chart), and `scenarios/<id>.json` (facts only, never an
  answer). The bank, people, airlines, flights and fares are fictional.
- Fixtures come from the seeded generator `src/plugin/tools_dev/generate.py` (on `tools_dev/worldgen.py`);
  a test checks it reproduces the committed files byte for byte.
- The shared core `src/plugin/world.py` is vendored byte-identical into `verifier/world.py`, and the
  oracle `rules.py` is byte-identical in `src/plugin/` and `verifier/`.
- Python 3.12 or later, with dependencies pinned by `uv.lock`.

## Verifier

`verifier/delegation.py` reads the fixtures through `Path(__file__)`, computes the oracle with the shared
`rules.py`, and checks the submission in five ordered stages. Each check has a stable reason code; the
message names the first failing check, its first failing traveler with the rule and the minutes or ids
involved, and how many more fail. Later stages are skipped.

1. **Answer key:** `reference-matches-oracle`.
2. **Referential integrity:** `travelers-known`, `travelers-unique`, `travelers-complete`, `approver-ids-known`.
3. **Internal consistency:** `upgrade-levels-match-cabins`, `allowed-matches-levels`,
   `upgrade-approver-matches-levels`, `differential-matches-levels`, `no-self-approval`.
4. **Policy against the oracle:** `entitled-cabin-correct`, `funding-correct`, `differential-correct`.
5. **Approvals against the oracle:** `pre-trip-approver-correct`, `budget-holder-correct`.

Scoring:

- **Valid only when every traveler's entry is exactly right** (score 1.0), and the score is 1.0 only then.
- **Partial credit:** the number of delegation members listed exactly once whose entry equals the oracle's
  exactly, divided by the larger of the delegation's size and the number of distinct traveler ids submitted.
  `details.exact_travelers` lists them. So one typo'd approver id, one dropped traveler or one repeated
  traveler in a delegation of four scores 0.75, and one extra traveler 0.8: an integrity failure costs
  exactly the travelers involved, never the whole answer. Being wrong in either direction (economy for
  business or the reverse, a differential too high or too low) costs the same, the whole traveler.
- Nothing else earns credit: an empty list, a one-size "all economy, the President signs" answer, or
  another delegation's answer scores 0.0 (or the share of any entry that happens to be identical).
- A `reference-matches-oracle` failure means the plugin's own answer key is broken; it is scored 0.0.
- Each constraint in `details.constraints` carries `expected` and `actual` keyed by traveler.
- Travelers may come in any order. Shape errors (wrong type, unknown Enum value, missing or extra
  field, `null` for a required field) never reach the verifier: NanoAgent's `build_output` refuses them.
- The verifier is pure stdlib and never raises: an unexpected value, an unknown scenario, or an unknown
  task or tool id becomes a `verifier-error` verdict. Tool outputs are also checked against the fixtures
  (`verify_output`).

## Validation

`tests/` covers the brief's test matrix: correct, incorrect, missing (dropped traveler, empty list),
malformed (as `build_output` rejections), unknown and duplicate travelers, an unknown task or tool id, an
empty delegation; boundaries at 239/240 minutes, legs adding up, layovers excluded, every senior role,
training vs senior role (a senior training participant keeps business), a request below the entitlement,
every upgrade distance, a negative `upgrade_levels`, the cost differential at every distance and a cabin the
itinerary does not sell, Manager grade at every grade; the approver walk-up and a `reports_to` cycle, which
is refused rather than walked forever; a travelling Budget Holder who signs for colleagues but never for
themselves; nullable fields null exactly when nothing applies; partial-credit scoring (integrity failures,
lazy, other-scenario and empty answers, symmetry of wrong directions); every contract field
typed and described (units, formats, list order, the meaning of null) and no free text in the graded output
(`tests/test_contract.py`); oracle == the hand-written
`tests/cases/<scenario>.json`; `rules.py`/`world.py` identity; handbook == `instructions`; fixture and
org-chart integrity; generator reproducibility; typed-facts-only derivability; trap coverage across the
scenarios (both sides of 240 minutes as a nonstop and as a connection, a senior training participant, a
non-Beijing origin); tool-output size (under about 1.5k tokens); the §11 cross-policy row re-based on AIIB (780 in-air
minutes gives "other staff" business); a real MCP server round trip; and a scripted, no-LLM end-to-end run
per scenario whose gold answer passes and whose broken answers fail with their reason codes.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, the task and its handbook instructions
├── contract.py      # typed inputs and outputs of every tool and the task (Enums, int minutes)
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # MCP server (__main__.py), tools, world.py (shared core), rules.py (oracle), fixtures
│   ├── data/        # handbook.md, the fixture JSON files and scenarios/
│   └── tools_dev/   # the seeded fixture generator (development only)
├── tests/           # verifier matrix, oracle cases, scripted agent, rules, tools, fixtures, contract
├── ui/              # renderers.js (approval slips for DelegationOutput) and renderers.css
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: delegation.py (task), trip_request.py, itineraries.py, rules.py, world.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv run python -m plugin.tools_dev.generate   # rewrite the fixtures; the tests then check them
```

To run the agent, use `nanoagent plugin agent config=agent.yaml home=<run folder>` with `arguments` set to
a JSON file such as `{"scenario": "hanoi-grid-mission"}`. It needs `OPENROUTER_API_KEY` in the
environment, not in this repo.
