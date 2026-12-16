# [ ] pt-purged-walkforward

**Decision: Drop. Quant-research and ML-engineer work setting up a backtest; once the rules are written it is counting rows (train, gap, validation, gap, test, shift forward) any model can code without the skill, and standard tools already build these folds**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, backtest validation

Skill summary: It splits a price history into rolling periods for training, tuning and testing a trading model, leaving gaps between them so the model can't see information from the period it is tested on

Background (non-technical general description): When testing a trading or forecasting model on historical prices, researchers split the data into successive training, validation and test periods that roll forward in time. Because a prediction label looks some days ahead, data near the boundaries can leak information, so gaps called purging and an embargo are left between the periods, a practice from quantitative finance. Quant researchers and machine-learning engineers who backtest models need these folds laid out correctly

## [ ] Task prompt

- Example: I'm backtesting a short-horizon model on Apple's 2024 daily bars, attached. The plan is 120 sessions of training, 40 of validation and 20 of test, rolling forward by the test window. Labels are 5-day forward returns, and I'd like a 2-day embargo on top of the purge. What dates does each fold cover?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who validates a trading model with walk-forward splits can use it, and it can work together with other backtest skills
- Unique and specific to the task prompt: No
  - Reason: It works for any price file and any train, validation and test sizes
- Reasonable: No
  - Reason: Only quant researchers and ML engineers set up these folds, and it is counting rows
- Why this specific skill: It fixes the exact layout: both gaps equal to horizon plus embargo, counted in file rows, rolling by the test length
- Could other common skills do it: No
  - Reason: The exact fold layout and the rule that an incomplete fold is never shown are given only in the skill, and common skills would choose their own conventions

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the dates of every fold the prompt asks for, the expected lines come from the solver in verifiers/logic.py run on each case's price file, and the Fold line format and Folds: none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every fold line exactly, so an off-by-one on any boundary or an extra fold fails
- Corner cases: A last fold that ends on the last row is kept (case 002) and a file too short for one fold gives Folds: none (case 003). Whitespace inside a line is not normalized, so a missing space after a semicolon is rejected even if the dates are right. In case 002 the prompt's "next day's return" is read as a horizon of 1 and an embargo of 0, which is an interpretation

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches a daily price file; train, validation, test, horizon and embargo are typed into the verifier from the prompt (006 80/20/10, horizon 8, no embargo; 007 60/15/10, 5 and 3; 008 24/8/3, 1 and 4; 009 90/10/21, 15 and 2; 010 30/45/15, 5 and 1)
- Review points it touches: Decision (Drop: quant/ML backtest setup, counting rows that standard tools do): not addressed; the cases are of the same kind
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:
