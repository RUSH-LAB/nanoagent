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
