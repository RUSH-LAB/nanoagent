# [ ] pt-news-asof

**Decision: Drop. Quant-research work checking a trading backtest; once the rules are written (arrived by the decision time, published in the window, tagged with the tickers, each story once) it is a simple filter any model can code without the skill, and the vendor snapshot and articles are made up**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, backtest news

Skill summary: When testing a trading strategy on past data, it picks only the news articles that were already published at each decision time, so the test can't cheat by using later news, and counts reprints of the same story once

Background (non-technical general description): Backtesting means testing a trading strategy on historical data to see how it would have done. A common mistake is look-ahead, letting the model use information that was not yet available at the decision time. Quant researchers who test news-driven strategies need to select only the articles a model could really have seen, and news vendors often deliver the same story several times through syndication

## [ ] Task prompt

- Example: I'm backtesting our bank news signal and want to sanity check one decision point: 4pm UTC on 18 November 2026, looking back 48 hours, for JPM and BAC. Which articles in the attached vendor snapshot would the model actually have had in hand?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the news vendor's snapshot columns, such as story_id, published_utc and received_utc, and that syndicated copies share a story_id
    - Why bundle: Anyone who backtests a model on news can use it, and it can work together with other backtest skills
- Unique and specific to the task prompt: No
  - Reason: It works for any decision time, ticker list and lookback on any snapshot in this format
- Reasonable: No
  - Reason: Only a quant researcher building a trading model would ask, and it is a simple filter on made-up news
- Why this specific skill: It separates the received time from the published time and counts each story once
- Could other common skills do it: No
  - Reason: The rule that an article counts only if received by the decision time, with the lookback on the published time, and the dedup order exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the article list the prompts ask for, the expected ids are computed from each snapshot by checks.py and feed.py, and the order and the None line are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the id list exactly including order, so an extra, missing or reordered article fails
- Corner cases: Both ends of the lookback and a copy received a second late are handled (case 003 has an article received at 20:00:45 for a 20:00 decision). Times are compared by parsing to seconds and ties by plain text id, as the skill says. Ticker matching is case-sensitive; an answer with bullets or ids in a code fence line is rejected even if the ids are right

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches news_snapshot.csv; tickers, decision time and lookback hours are typed into the verifier from the prompt (006 DAL 2 h, 007 V and MA 3 h, 008 AMD 1 h, 009 COST and TGT 4 h, 010 F 6 h, all on March 9 2026)
- Review points it touches: Decision (Drop: quant backtest check, a simple filter on made-up articles): not addressed; the cases are of the same kind
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:
