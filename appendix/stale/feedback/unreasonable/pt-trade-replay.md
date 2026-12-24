# [ ] pt-trade-replay

**Decision: Drop. Not a real situation: the practice-trading app already shows the account's holdings, cash and profit, so no one replays a made-up trade log by hand; the rules for ordering same-day trades and "rejected" trades are invented, and turnover and HHI are quant-desk measures**

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, trade accounting

Skill summary: It replays a log of trades in date order and reports where the account ends up, including positions, cash, profit taken, fees, how concentrated it is and which trades were rejected

Background (non-technical general description): A trade log records each buy and sell order a trader or paper-trading account made. Investors replay it to see where the account ended up, with holdings, cash, profit actually realized, fees paid and how concentrated the portfolio is. Brokers, auditors and individual traders reconstruct accounts this way. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Back in spring 2025 I paper traded for a couple of months to see if I could actually do this before putting real money in. The log is attached and the account started with $20,000. Can you replay it and tell me where I stood at the close on April 30, 2025? KO 72.55, DIS 90.95, AMZN 184.42, CRM 268.75.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one account's own trade-log columns and its own rules for rejecting a row
    - Why bundle: Anyone who keeps a trade log can use it, and it can work together with other skills such as performance reporting
- Unique and specific to the task prompt: No
  - Reason: It works for any log in this format and any starting cash and prices
- Reasonable: No
  - Reason: Not a real situation: the trading app already shows the account, and the replay rules are invented
- Why this specific skill: It fixes the order of processing, the rejection rules, first in first out and the exact report lines
- Could other common skills do it: No
  - Reason: The rejection rules, the id tie-break on the same date and the report definitions such as turnover and cash exposure exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the final report the prompts ask for, the expected lines come from the replay in verifiers/replay.py run on each trades.csv with the prices the prompt gives, and every line is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly at 2 or 4 decimals, so a wrong rejected trade, a wrong cost basis or a wrong order fails
- Corner cases: Same-day rows are ordered by id as text (case 003), an invalid log gives only Status: invalid-input (case 005 has a repeated id), and Position and Rejected lines may come in any order. Money is compared as 2-decimal text from floats, so a value on a rounding boundary could differ by a cent; a quantity that is not a whole number would crash the reader, but none is in the data

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches trades.csv; opening cash and closing marks are typed into the verifier from the prompt (006 $1,005 with same-day orders, 007 $4,000 INTC in three batches then trimmed, 008 $501 round trip with no holdings left, 009 $2,500 with cancelled rows, 010 $3,000 expecting Status: invalid-input)
- Review points it touches: Decision (Drop: the practice app already shows the account; invented ordering and rejection rules): not addressed; the cases are of the same kind
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:
