# [ ] pt-feedback-memory

**Decision: Drop. Developer-only work testing a trading bot's memory recall; the scoring (4 for profile, 2 for stock, 1 for market mood), the expiry and the ranking are the made-up system's own rules, and with them written out it is a filter, add and sort exercise any model can code without the skill**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, trading memory

Skill summary: A trading agent keeps notes on how its past trades went; it picks which of those notes are worth recalling for a new decision, by how well they match the investor, the stock and the market's mood, skipping out-of-date ones

Background (non-technical general description): Some automated trading systems keep a memory of past decisions and how they turned out, and recall the relevant ones when they face a new decision. Quant developers who build and test such systems need to replay what the system could have recalled at a past moment, using only what was known then. The rules are summarized in the skill.

## [ ] Task prompt

- Example: We're replaying Monday's NVDA decision to see what the agent should have had in its context. The client is on the growth profile and the regime model had us in a bull market. The decision went out at 5pm New York time on October 5, 2026. Our store keeps a memory for 30 days, and the prompt has room for five. The store's attached. Which memories should recall have pulled?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It follows one trading agent's own memory store format and its own scoring of 4 for profile, 2 for symbol and 1 for regime, with its own expiry and ranking rules
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any recall query against any store in this format, not just this prompt
- Reasonable: No
  - Reason: Only the developer of the trading bot would ask, and the scoring rules are made up
- Why this specific skill: The eligibility, score weights and tie-break order are this memory system's own rules
- Could other common skills do it: No
  - Reason: The scoring weights, the TTL rule and the ranking order exist only in the skill, so no common skill could know them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the hit list the prompt asks for, the expected lines come from the solver in verifiers/memory.py run on each case's memories.csv, and the Hit and Hits line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, so the ids, scores, order and count must all match
- Corner cases: Memories resolved exactly at the cutoff or exactly TTL days before are in the data (case 003) and the code includes both ends as the skill says. The id tie-break sorts as text, so mem-10 comes before mem-9, which agrees with the skill's A to Z order; a numeric sort would be rejected. New York time is turned into UTC by the agent and the cutoff is hard-coded in the verifier, so the DST rule is not checked by the code

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches memories.csv; profile, ticker, regime, cutoff time, TTL and count are typed into the verifier from the prompt (006 balanced SPY bear, 90-day lifetime, eight slots; 007 income TLT bear, 21 days, two; 008 growth AAPL bull, 120 days, six; 009 conservative MSFT bull, 100 days, one; 010 aggressive NVDA bear, 60 days, five)
- Review points it touches: Decision (Drop: developer-only trading-bot memory scoring, a filter-add-sort exercise): not addressed; the cases are of the same kind
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:
