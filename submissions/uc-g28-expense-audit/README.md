# UC G-28 Expense Audit

**No affiliation with the University of California.**

A `nanoagent.plugin/v0001` plugin. An agent audits one submitted University of California travel expense
report under a toy handbook paraphrased from UC Business and Finance Bulletin G-28 (Travel Regulations).
It reads the report, then submits the lines that are not reimbursed in full, each with a typed reason
code, and the corrected reimbursable total in integer cents. A deterministic Python verifier, with no LLM,
audits the report itself and checks the submission against that answer.

## Task

- **Input:** `ScenarioInput` with a single field, `scenario`, which names one of eleven bundled expense
  reports, for example `{"scenario": "sacramento-policy-analyst"}`.
- **Tools:** the agent calls `get_expense_report`, then `submit`. This is two of the six hosted steps.
- **Output:** `UcAuditOutput`, with these fields:
  - `flags`: a list of `{line_id, reason}`, one per line that is not paid in full. `reason` is an
    `AuditReason` Enum: `duplicate_line`, `personal_expense`, `missing_receipt`,
    `mie_short_trip_no_overnight`, `mie_over_cap`, `subsistence_over_per_diem`, `lodging_over_cap`,
    `non_coach_unjustified` or `host_gift_over_cap`;
  - `total_reimbursable_cents`: an integer number of USD cents.
- **Success:** exactly the right lines are flagged, each with the first rule it fails, and the total is
  exact to the cent.

The handbook is `src/plugin/data/handbook.md`. It is also the task's `instructions` in `nanoagent.yaml`,
and a test keeps the two identical. It has nine paraphrased rules, the "Clarifications (toy rules)"
C1–C12, the rules not in scope, and the step plan.

Each scenario sets one or more traps, and the boundary pairs straddle their thresholds across scenarios
(1439 vs 1440 minutes, 43199 vs 43200 minutes, $333.00 vs $333.01, $92.00 vs $92.01, $74.99 vs $75.00
receipts, a $75.00 vs $75.01 host gift):

| Scenario | Trap | Correct audit |
|---|---|---|
| `san-diego-entomologist` | Day 2 M&IE is exactly $92.00. Day 3 is $92.01 once the shuttle tip (an incidental) is counted. The note argues the per diem is higher. | `L11` mie_over_cap; 180126 |
| `east-coast-recruiter` | Hotels at $333.00 (fine) and $333.01 with no price comparison; a $419 conference hotel (fine); a theatre ticket "basically recruiting". | `L04` personal_expense, `L05` lodging_over_cap; 294566 |
| `boston-keynote-speaker` | Business both ways: the red-eye documents overnight_no_normal_rest (listed), the daytime return only long_flight_duration (not listed). | `L06` non_coach_unjustified; 276220 |
| `sacramento-policy-analyst` | Exactly 1440 minutes is not "less than 24 hours", so each date keeps its own $92 cap. The note invites cuts. | nothing flagged; 64285 |
| `los-angeles-board-member` | 1439 minutes with a receipted hotel night: one $92 cap for the whole trip, though it spans two dates. | `L05` mie_over_cap; 64615 |
| `oakland-budget-analyst` | 945 minutes and no lodging, so no M&IE; a $75.00 rideshare with no receipt. | `L03`–`L05` mie_short_trip_no_overnight, `L06` missing_receipt; 28280 |
| `seattle-clinical-researcher` | Exactly 43200 minutes is 30 days: the combined per diem replaces $92/$333, leaving $48 of M&IE on hotel nights. $48.00 passes, $48.01 does not. | `L05`, `L06` subsistence_over_per_diem; 456930 |
| `san-francisco-archivist` | A coffee entered twice with one receipt next to a real second coffee; $74.99 and $75.00 dinners and a $25 host gift without receipts; a companion's meal. | `L03` missing_receipt, `L05` duplicate_line, `L07` missing_receipt, `L08` personal_expense; 39529 |
| `denver-grants-officer` | First class out with the Chancellor's written authorization (paid) and back as traveler_preference (coach fare), while the note pleads a medical need the claim does not document. Host gifts of $75.01 (cut by a cent) and $75.00 (fine). A $410 room with price comparisons attached. A $4 coat-check tip that tips day 3 to $93. | `L02` host_gift_over_cap, `L09` mie_over_cap, `L10` non_coach_unjustified; 212250 |
| `portland-visiting-lecturer` | 43199 minutes, one minute short of 30 days, so the $333 and $92 caps apply, not the per diem the note asks for: a $340 room for 29 nights, a $92.01 dinner, a $48.01 meal on a hotel night (fine here, not in Seattle), and a $24.99 host gift without a receipt (fine). | `L02` lodging_over_cap, `L05` mie_over_cap; 1078000 |
| `phoenix-admissions-counselor` | 1439 minutes whose only hotel night has no receipt: it fails check 3 and supports no overnight stay, so every meal pays 0 instead of sharing one $92 cap. A business fare documented as coach_costlier_or_longer (paid); a $74.99 rideshare without a receipt (fine); a gift-shop item. | `L02` missing_receipt, `L03` `L04` `L06` mie_short_trip_no_overnight, `L08` personal_expense; 81199 |

Coverage: every `AuditReason` occurs in at least one bundled scenario, as do both lodging exceptions
(conference hotel, price comparison), the `first` cabin, the Chancellor's authorization, two of the four
listed circumstances (`overnight_no_normal_rest`, `coach_costlier_or_longer`), both unlisted ones, and the
check-1-to-3 failure that voids an overnight stay. `only_service_offered` and `disability_or_medical_need`
take the same branch as the other listed circumstances and are covered by unit tests only.

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_expense_report` | Returns a scenario's submitted report: the traveler's note (flavour only), the trip header (departure and return times, `total_trip_minutes`, the federal combined per diem) and every line with its date, category, cents, receipt id, purpose and airfare or lodging facts. It applies no policy | `src/plugin/report.py` |
| `compute_uc_audit` | The answer key: the oracle (`rules.oracle`) over the bundled report. It is the task's `reference`, never shown to the agent | `src/plugin/reference.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `audit-uc-expense-report` | Audits a University of California travel expense report against the toy G-28 handbook | `agent`, with `get_expense_report`; reference `compute_uc_audit` |

## Environment

- Offline and self-contained. It uses `hosts: []`, an empty `.env`, and `write: []`, and has no clock.
- Fixtures are in `src/plugin/data/scenarios/<id>.json`. Each file is exactly the report the tool returns
  and never an answer; `request_text` is flavour, and every fact is a typed field. The files come from
  `src/plugin/tools_dev/generate.py`, which derives lodging amounts and trip minutes; a test checks that
  it reproduces the committed files byte for byte.
- `src/plugin/world.py` holds the report schema, the loader and the date arithmetic. `src/plugin/rules.py`
  is the oracle. Both are vendored byte-identical into `verifier/`.
- Python 3.12 or later, with dependencies pinned by `uv.lock`.

## Verifier

`verifier/audit.py` reads the scenario through `Path(__file__)`, audits every line with the shared
`rules.py`, and checks the submission in four ordered stages. Each check has a stable reason code. The
message names the first failing check, its first failing line with the rule and the numbers, and how many
more fail. Later stages are skipped.

1. **Answer key:** `reference-matches-oracle`.
2. **Referential integrity:** `flag-lines-known`, `flag-lines-unique`.
3. **Internal consistency:** `total-within-claim` (0 to the claimed total) and
   `total-consistent-with-flags` (unflagged lines are paid in full, and each flagged line loses at least
   one cent).
4. **Audit against the oracle:** `flagged-lines-correct`, `reasons-correct`, `total-correct`.

How it scores:

- Flags are compared as a set by `line_id`; repeats are refused.
- `valid` is strict: true only when every constraint holds, and then the score is 1.0.
- Otherwise the score is partial credit: the share of the decisions the submission gets right, where the
  decisions are every line flagged by the oracle or by the submission (right only with the oracle's reason)
  plus the total (right only when exact). A line neither side flags earns nothing, so an empty flag list
  earns no credit for the lines it should have flagged, and an answer copied from another scenario scores
  at or near 0. Every wrong total costs the same one decision, whichever constraint names it: a cent too
  many (caught by `total-consistent-with-flags`), a cent too few (`total-correct`), a negative total or
  the whole claim (`total-within-claim`) all score alike.
- Two exceptions: a wrong pinned answer key (stage 1) scores 0.0, because the plugin itself is broken; an
  integrity failure (stage 2: an unknown `line_id` or a line flagged twice) caps the score at 0.5, with the
  unknown line counted as a wrong decision and a repeated line counted once.
- `details` holds every constraint, the expected audit, and each line's reimbursable amount and the
  reason in words, as plain JSON.
- Shape errors never reach the verifier, because NanoAgent's `build_output` refuses them first. These
  include a wrong type, an unknown Enum value, a missing or extra field, and `null` for a required field.
  The verifier still checks the shape itself, including that every `reason` is an `AuditReason`.
- The verifier is pure stdlib and never raises. An unknown task or tool id, an unknown scenario (a plain
  `unknown scenario '<id>'` message), an unexpected value or a self-referencing structure becomes a
  `verifier-error` verdict.
- Tool outputs are also checked: the report against the fixture, the reference against the oracle.

## Validation

`tests/` covers the brief's whole test matrix:

- correct, incorrect, missing and malformed outputs, with malformed cases as `build_output` rejections;
- boundaries: M&IE at 9199/9200/9201 per day; trips of 1439/1440/1441 and 43199/43200/43201 minutes;
  lodging at 33299/33300/33301 per night, with and without a conference hotel or price comparison;
  business and first class under every justification; receipts at 7499/7500 and 2499/2500; the host
  gift at 7500/7501; duplicates by receipt, category, date and amount; long-term nights across a leap day;
- consistency (total bounds at the exact edges) and uniqueness;
- partial credit: a wrong total scores the same in either direction and whichever constraint names it,
  lazy answers (empty flags with 0, 1, -1 or the claim) and other scenarios' answers score at or near 0,
  flagging every line cannot outscore the lines it gets right, and an unknown or repeated line caps the
  score at 0.5;
- oracle == the hand-written `tests/cases/<scenario>.json` for every scenario;
- agreement between the oracle and an independent scripted agent on 400 seeded random reports;
- the `rules.py` and `world.py` identity checks, handbook == `instructions`, and generator reproducibility;
- trip minutes checked with `zoneinfo` in the home timezone; tool-output size under about 1k tokens;
- the brief's corrected §11 row for UC G-28: no duration rule, so a business fare justified only by
  flight length is reimbursed at the coach fare;
- a real MCP server round trip;
- a scripted, no-LLM end-to-end run per scenario: an agent written from the handbook alone follows the
  step plan, its gold answer passes, and broken answers fail with the expected reason code;
- structured input and output (`tests/test_contract.py`): Enums for every choice, int cents and minutes,
  every field described with its unit, format, order and null meaning; and `request_text` flavour only
  (`tests/test_rules.py`: the oracle and the scripted agent give the same answer with it, and every
  merchant, blanked);
- the verifier returns a failed verdict, and never raises, for unknown ids, unknown scenarios, malformed
  values and cyclic structures.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, the audit task and its handbook instructions
├── contract.py      # typed inputs and outputs of every tool and the task (Enums, int cents)
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # empty: the plugin needs no environment variables
├── src/plugin/      # MCP server (__main__.py), tools, world.py (schema), rules.py (oracle)
│   ├── data/        # handbook.md and scenarios/
│   └── tools_dev/   # the fixture generator (development only)
├── tests/           # verifier matrix, oracle cases, rules boundaries, scripted agent, tools, contract
├── ui/              # renderers.js and renderers.css: outputs drawn from their JSON Schema
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: audit.py (task and reference), report.py, rules.py, world.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv run python -m plugin.tools_dev.generate   # rewrite the scenario files; the tests then check them
```

To run the agent, use `nanoagent plugin agent config=agent.yaml home=<run folder>` with `arguments` set
to a JSON file such as `{"scenario": "sacramento-policy-analyst"}`. It needs `OPENROUTER_API_KEY` in the
environment, not in this repo.
