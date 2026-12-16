# [ ] yw251-rate-limit-replay

**Decision (suggested by AI): revise-needed. The verifier is computed by code from each case's files, but most prompts name the rule their case tests (README.md:40 forbids restating a rule the skill decides), 009's prompt gives the answer away, and no case is changed by float arithmetic although the skill and 004's prompt make exact arithmetic the point**

Author: yw251 (submitted by RixinLiu in PR #78)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: log replay, API rate limiting

Difficulty: Medium
  - Reason: A short script replays the log, but it has to get several rules right at once: stable sort on ties, duplicates checked before exemptions, case-insensitive OPTIONS, the refill capped at capacity, and a rejected request that keeps its tokens; each case trips on one or two of them

Skill summary: It replays an API gateway's request log through each client's token bucket under the tier and route costs in the policy file, decides for every request whether it was allowed, rejected, exempt or a duplicate, and saves the decisions with their totals

Background (non-technical general description): An API gateway limits how fast each customer can call it: each customer has a bucket of tokens that refills at a steady rate up to a cap, and each call spends tokens according to how heavy it is; a call that finds too few tokens is refused (HTTP 429). When a customer complains about being refused, an engineer replays the logged calls through the same rules to see which ones should have been refused and why

## [ ] Task prompt

- Example: A free-tier user complained that they got rate limited during a short burst yesterday. I exported the policy config and their ten gateway requests. Could you replay the token bucket, write decisions.csv, and give me the summary counts? (001)
- Natural or too structured: Too structured in most cases
  - Reason: 001 reads like a real request, but most others name the rule their case tests: 006 "making sure exempt calls don't consume tokens", 004 "using exact arithmetic", 002 "in proper sorted order", 008 "one tenant isn't explicitly listed in the client map so it uses the default tier", 010 lists every trap ("unsorted timestamps, millisecond ties, CORS preflights, retries, and mixed tiers"). 009 states the expected result ("confirm zero requests would have been rejected"). Every prompt also names the output file decisions.csv, which the skill already fixes

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It fixes one gateway's policy format and its exact rules: duplicates by req_id before exemptions, first request starts a full bucket, rejected requests spend nothing
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It is general to any log and policy in this format; it holds no case data
- Reasonable: Yes
  - Reason: Replaying a gateway log to explain 429s is a real on-call job, and token-bucket limits with per-route costs and tiers are how common gateways work
- Why this specific skill: The decisions depend on choices a generic token bucket leaves open (refill only on non-exempt requests, no debit on rejection, stable order for ties, duplicates never touching a bucket)
- Could other common skills do it: No
  - Reason: A generic rate-limiter description would not fix the duplicate, exemption and no-debit rules, and any of them changes the decisions

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier_NNN.py calls limiter.replay on the case's own policies.json and requests.jsonl (limiter.py:17-77), so decisions and counts are computed, not pasted. It checks the four summary lines in the last <answer> block and every decisions.csv row in order (limiter.py:91-115), as the skill's Output format states
- Too vague, what it would miss: Not too vague; every row and count is compared exactly. Exact arithmetic is required by the skill but never tested: a float replay gives the same decisions in all ten cases
- Corner cases: Cells are stripped and blank rows dropped (limiter.py:87-88), and a UTF-8 BOM is accepted. Ties are broken by original line order (limiter.py:31), which the skill states. An exempt request that creates a bucket changes nothing in any case, since a new bucket starts full and refill is capped

Feedback from human on verifiers:

## Updates from student PRs

### PR #78 (RixinLiu, yw251): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: new task: skill replay-rate-limits (replay an API gateway request log through a multi-tier token bucket with exact rational arithmetic, writing decisions.csv), env/, solver verifiers/limiter.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces yw251's dropped tasks
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the merged branch. Task prompt: 001 says "yesterday" in an absolute (not relative-dates) case
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all new in PR #78; `./run.sh check task=yw251-rate-limit-replay` fails only on the 001-005 line (expected for 10 cases). Replaying each case with one rule broken (sorting, ties, duplicates, OPTIONS case, exemptions, route costs, capacity cap, debiting rejections, floats) shows each case is changed by a different set: 002/004 by sort order, 003/009 by duplicates, 006 by lowercase "options", 007 and 010 by the capacity cap, 010 by nearly all. 005 and 008 are caught only by route cost, tie order and debiting rejections, the rules 001 already tests apart from ties. 009 is weak: it has no rejections, so only duplicates and exemptions matter, and its prompt says the answer is zero rejections. The data is hand-made (ids like r01, ex01, ok01; clients starter-1, ms-client, dec-client; timestamps starting at 1775000000000), realistic in shape but small (7-24 requests) and visibly built per rule. 001-009 share one policies.json except 004 and 010
- New problems: (1) Exact arithmetic is never tested: a float replay gives every case's decisions unchanged, although the skill makes it a rule (SKILL.md "never binary floats") and 004's prompt is about it. (2) Most prompts name their case's trap or rule (see Task prompt), against README.md:40-81 "never restates a rule the skill decides" and "no sentence exists only to make the task work". (3) 001 and 009 say "yesterday" in absolute cases; the answer does not depend on the date, so this is harmless
- **Suggested decision: revise-needed** — Move from new to revise-needed: the solver and verifier are sound, but the prompts need rewriting without the rule hints, 009 needs a case where rejections are possible and not announced, and at least one case should hit a boundary where floats give a different decision.
