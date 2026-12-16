# [ ] pt-policy-revision

**Decision: Drop. Quant-desk work tuning a trading model's confidence cut-off; the costs (1 for a skipped signal, 0 for a right trade, 3 for a wrong one) and the tie-break are the made-up desk's own rules, and with them written out it is filtering and counting any model can code without the skill**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, signal calibration

Skill summary: A trading signal comes with a confidence score; it picks the confidence cut-off for acting on the signal that would have cost the least in past results, given a fixed cost for each kind of mistake

Background (non-technical general description): Systematic trading models produce signals with a confidence strength, and the firm sets a threshold above which the signal is acted on. Quant teams periodically review that threshold by looking at how past forecasts turned out, using only outcomes that were already known at the review date. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Time for the quarterly look at our signal's confidence threshold. I've attached everything the journal has so far. Go by what had resolved as of midnight UTC on October 1. We're running at 70 right now, and the options on the table are 0, 40, 70, 100 and 101. Where should it sit?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It uses one signal desk's own feedback journal format and its fixed error costs of 1, 0 and 3
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any cutoff, candidate list and journal in this format
- Reasonable: No
  - Reason: Only a trading firm's quant team would ask, and the costs are made up
- Why this specific skill: The costs, the maturity rule and the tie-break are this desk's own rules
- Could other common skills do it: No
  - Reason: The cost of 1 for abstaining and 3 for a wrong trade, and the tie-break by distance to the current threshold, exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the threshold, the cost at every candidate and the rows used, the expected lines come from the solver in verifiers/policy.py run on each feedback.csv, and all the lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, including each candidate's cost and the list of row ids
- Corner cases: Rows resolved exactly at the cutoff count (case 005), a holdout row is dropped, and with no mature rows every cost is 0 and Rows used is none (case 004). Ids sort as plain text, which the skill says. Times are compared as strings, which is fine for this fixed UTC format; a candidate list in a different order in the answer is rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches feedback.csv; review time, candidate thresholds and current setting are typed into the verifier from the prompt (006 Sep 10 with 35/55/70/90 at 65; 007 May 6 with 75/45/101 at 75; 008 Nov 30 with 0/50/95/101 at 50; 009 July 5 with 71/75/85 at 73; 010 Nov 2 with 59-62 at 60)
- Review points it touches: Decision (Drop: quant-desk confidence cut-off tuning with made-up costs): not addressed; the cases are of the same kind
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:
