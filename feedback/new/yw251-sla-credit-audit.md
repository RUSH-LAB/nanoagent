# [ ] yw251-sla-credit-audit

**Decision (suggested by AI): done. Checking a cloud vendor's monthly SLA credits against the contract and an incident export is a real finance/ops job; the skill states every rule the cases test (exclusions, clipping to the month, merging overlaps, strict tier thresholds, half-up rounding), and code computes each answer from the case's own files. Weak points are prompts that name the trap and made-up contract/export formats**

Author: yw251 (submitted by Rixin Liu (RixinLiu) in PR #78)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: calculation, cloud SLA credits

Difficulty: Easy
  - Reason: One short stdlib script (datetime, Fraction, Decimal) over 2-18 incident rows; every trap (planned maintenance, excluded causes, end <= start, month clipping, overlap merging, leap February, strict `<` at the threshold, ROUND_HALF_UP on half cents) is stated in the skill, so the work is following the rules exactly

Skill summary: From a contract file (fee, excluded causes, credit tiers per service) and an incident CSV, it works out each service's downtime in the billing month, its uptime percentage and the credit owed; for example, a 35-minute router fault on a $12,000 api-gateway in April 2026 gives 2100s, 99.9190% uptime, below 99.95% so a 10% credit of $1200.00

Background (non-technical general description): Cloud providers promise a monthly uptime (say 99.95%) and owe the customer a percentage of the monthly fee back as a service credit when they miss it, with bigger credits for worse months. To claim or check that credit, a customer's finance or ops team must count only outages the contract covers (not planned maintenance or the customer's own mistakes), count overlapping alerts once, keep only the part inside the billing month, and compare the resulting uptime with the contract's tiers

## [ ] Task prompt

- Example: April 2026 billing just closed and finance wants to know if our cloud vendor owes us any SLA credits. I attached our contract terms and the UTC incident log for the month. Can you work out each service's downtime, uptime, and credit owed?
- Natural or too structured: Natural, but several name the trap
  - Reason: 001, 004, 006, 008 read like real requests. Others point at the rule being tested: 005 lists every ignore rule ("customer misconfigurations, an internal staging service that isn't under contract, and a couple of timestamps where end is not after start"), 007 asks for "the exact rational uptime" of outages "right on the exact uptime threshold boundaries", 009 says the export is "unsorted with back-to-back handoff entries", 010 says "Watch out for holiday freeze maintenance, cross-month rollovers, and duplicate alerts"

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It is tied to this `contracts.json` schema (`monthly_fee_usd`, `excluded_causes`, `tiers` with `below_uptime_pct`) and this incident CSV's columns, and fixes conventions a contract would state (strict `<`, largest matching tier, half-up cents)
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It holds no case data and works for any month, services and tiers in that format
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The answer depends on contract conventions a model would otherwise guess: equality at the threshold earns no credit, adjacent and overlapping outages merge, Decimal half-up instead of Python's banker's/float rounding (008: $333.50 x 15% = $50.025 -> $50.03)
- Could other common skills do it: No
  - Reason: The input schema and the tier/rounding conventions are specific to this skill

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier calls `compute_audit(case, year, month)` in `verifiers/sla.py:63-104`, which reads the case's own `contracts.json` and `incidents.csv` and applies the skill's rules with Fraction/Decimal; the year and month passed match each prompt (e.g. 004 Feb 2024, 010 Dec 2025). Every rule it applies is in the skill
- Too vague, what it would miss: Not too vague; `check_audit` (`sla.py:115-125`) compares every line of the last `<answer>` block exactly: downtime seconds, uptime to 4 decimals, credit %, dollars and the total
- Corner cases: Exact line match means any extra spacing inside a line or a missing `$` fails, as the skill's format requires. Merging adjacent intervals never changes the summed seconds, so 009's "touching" rows are not a real trap

Feedback from human on verifiers:

## Updates from student PRs

### PR #78 (RixinLiu, yw251): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: new task: skill compute-sla-credits (monthly cloud SLA downtime, uptime and service credits from contract tiers and an incident export), env/, solver verifiers/sla.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces yw251's dropped tasks
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the merged branch
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, each built around one rule, expected answers computed by `sla.py`: 001 planned maintenance skipped (credit $1200.00); 002 four overlapping checkout alerts merged to 1800s; 003 incidents crossing both ends of January clipped; 004 leap February 2024 where 29 days keeps ledger-db at 99.9509% (28 days would give 10%); 005 excluded causes, an uncontracted service, zero and negative durations; 006 `TRUE` maintenance and small blips, all credits $0.00; 007 1296s = exactly 99.95% (no credit) vs 1297s (10%) vs 2592s = exactly 99.90% (10%, not 25%); 008 custom two-tier contract with half-cent credits ($50.03, $146.13); 009 unsorted rows, an 8.5-hour power failure at 50%; 010 six services mixing every rule, half-cents on $19,750.50 and $8,333.50. The cases differ in substance, but the data is visibly hand-built for each rule: 007's services are named `exact-edge-a/b/c` and its prompt says "two" outages for three rows; 008's fees ($333.50, $417.50) exist only to land on half cents; 006 has an all-zero answer but is not degenerate: counting the `TRUE` maintenance row would put cdn-edge at 99.7037% (25%), and counting the excluded `quota_exceeded` row would put metrics-ingest at 99.7917% (25%). 009's "adjacent handoff" rows can't change any number.
- New problems: Six prompts name the trap they test (005, 007, 009, 010, and 002/003 less so), which the README calls a sentence that exists only to make the task work. Contract JSON and incident CSV are an invented schema, not a real provider's SLA page or status export. `./run.sh check task=yw251-sla-credit-audit` reports only the expected 001-005 count line; all ten verifiers compute EXPECTED without error.
- **Suggested decision: done** — A real job, a general skill that states every rule tested, and a deterministic verifier computing each answer from the case's own files; the trap-naming prompts (005, 007, 009, 010) and 007's placeholder service names are worth a wording pass but not a blocker.
