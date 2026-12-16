# [ ] pt-technical-signals

**Decision: Revise. A real need with real price downloads, but the skill uses a non-standard "simple" RSI instead of Wilder's RSI that every chart (Yahoo, TradingView, brokers) shows, and the dividend-adjusted close instead of the close charts use, so the right answer differs from what the trader sees; switch to the standard RSI and the plain close**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, technical analysis

Difficulty: TBA
  - Reason: TBA

Skill summary: From a stock's daily closing prices, it works out its short-term and long-term average prices, a measure of whether it has risen or fallen too fast, and whether those suggest buying or selling on a chosen date

Background (non-technical general description): Technical analysis looks at a stock's past prices to guide trades. Common tools are moving averages (average closing prices over a set number of days), the RSI (a 0 to 100 gauge of recent buying versus selling momentum) and crossover rules, where a short average crossing a long one signals a buy or sell. Traders and analysts compute these from price history downloads such as those from Yahoo Finance. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Looking back at a trade I didn't take. I pulled Coca-Cola's daily history off Yahoo Finance, it's attached. Where were the 20-day and 50-day simple moving averages and the 14-day RSI at the close on March 31, 2025, and was it a buy, sell or hold by our crossover rule?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who looks at a stock's price history can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any ticker, date and windows
- Reasonable: Yes
  - Reason: Traders really check moving averages, RSI and the crossover at a past date
- Why this specific skill: It fixes the conventions: Adj Close for Yahoo files, the simple RSI instead of Wilder's, and the buy and sell rule
- Could other common skills do it: No
  - Reason: A common agent would use Wilder's RSI and Close, and the export formats and the signal rule are defined only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the two averages, the RSI and the signal the prompt asks for, the expected values come from logic.py run on the case's file or the prices told in the prompt, and the four lines with 2 decimals are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line as text at 2 decimals, so using Close instead of Adj Close or Wilder's RSI fails
- Corner cases: Rows after the as-of date are dropped (case 003 has a bad tick on Jan 14), the nasdaq file is newest first and is sorted, and the flat OTC stock of case 005 gives RSI 50.00 only when no price moved in the window. Numbers are compared as 2-decimal text, so a value on a rounding boundary computed a different way could be rejected; labels are matched without case

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches a price download (006 and 010 KO.csv, 007 Nasdaq HistoricalData_INTC.csv on Presidents Day Feb 17 2025, 008 FAST around its stock split, 009 a thinly traded bank CZBC); date, SMA windows and RSI period are typed into the verifier from the prompt
- Review points it touches: Decision (Revise: switch to Wilder's RSI and the plain close): not addressed; the new cases' expected answers use the skill's current simple RSI and Adj Close, so they change with that revision. Task prompt: five more prompts
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:
