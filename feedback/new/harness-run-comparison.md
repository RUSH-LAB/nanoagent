# [ ] harness-run-comparison

**Decision (suggested by AI): revise-needed. Rules, verifier and real exports are sound, but four of the ten cases reuse another case's exports byte for byte (007 is 010's reference half, 001 is 010's trial 1, 008's ours is 002's trial 2, 009 is 004's trial 2), and SKILL.md's example answer gives case 010's passed, input, output and time for two harnesses.**

Author: aneesha2500 (an127), PR #48
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: data analysis, agent benchmark evaluation

Difficulty: Easy
  - Reason: One short script over the attempts: keep each case's highest attempt_no, drop no-verdict cases from the means, pool by harness over all files, and round as stated. The traps are using the run-level metrics/score (which add retries) and counting unscored cases as failures. PR's Codex pilot got 10/10 right with 6.2 mean tool calls

Skill summary: From one or more RUSH Lab benchmark run exports (runs.json), it gives each harness's passes out of scored cases, unscored count, mean input/output tokens, mean time per case and input-token change against a named baseline harness

Background (non-technical general description): Teams that build AI coding agents run the same benchmark with several versions of their agent setup ("harnesses") and compare how often each succeeds and how many tokens and seconds it spends. The benchmark retries crashed attempts and some cases end without a verdict, so the raw totals mislead; someone has to turn the exports into a fair per-harness table

## [ ] Task prompt

- Example: The solver benchmark had some sandbox crashes in the first trial, I haven't rerun those yet. Can you summarize the three trials I have anyway, base variant as the reference? I need to know how many cases are still missing a verdict, too. (003)
- Natural or too structured: Natural
  - Reason: Short requests that name the exports and the baseline as a person would; none spells out the last-attempt or pooling rules. 005 is a terse note ("per-harness numbers please")

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the RUSH Lab export schema (runs, attempts, attempt_no, verdict, metrics) and the lab's own conventions: last attempt counts, unscored cases out of every mean, pooling trials by harness
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any set of RUSH Lab exports and any baseline harness
- Reasonable: Yes
  - Reason: The rules are what a fair comparison needs (retries would double-count tokens; crashes are not failures), and each is stated once with its rounding
- Why this specific skill: The run-level totals in the export include retries, so the right numbers come only from the lab's last-attempt and unscored rules
- Could other common skills do it: No
  - Reason: A generic data-analysis skill would not know which attempt counts or that no-verdict cases leave the means

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: EXPECTED = compare.summary(case, baseline) recomputes every line from the case's own runs.json files (verifiers/compare.py:19-55): last attempt by attempt_no, scored = pass/fail, pooling over all files, Fraction means, Decimal ROUND_HALF_UP. Every rule it applies is in SKILL.md; the baseline in each verifier matches its prompt (009: stop; 004, 007, 010: nanoagent; 008: base)
- Too vague, what it would miss: Not too vague; each line is compared exactly after collapsing whitespace (compare.py:69-77), so a wrong count, mean, rounding or sign fails
- Corner cases: No guard for means near a rounding half, but Fractions make the expected value exact. A run with a scored baseline of mean input 0 would divide by zero; no case has it. The 'harness with no scored case' line is never exercised by any case

Feedback from human on verifiers:

## Updates from student PRs

### PR #48 (aneesha2500, an127): Tasks of an127: cases 006-010 for four tasks, a rounding fix, and new task harness-run-comparison
- Merged: yes
- What changed: new task (replaces the dropped mbpp-verified-solver). Skill compare-harness-runs: from RUSH Lab benchmark run exports (runs.json), per harness passes/scored, unscored, mean input/output tokens, mean time per case and input-token change against a baseline; a case's result is its last attempt, a case with no verdict is unscored and out of every mean, harnesses pooled over all exports. 10 cases with real run exports (one to six runs.json each), shared solver verifiers/compare.py, env/ with no dependencies.
- Review points it touches: every field is new (no earlier review).
  - Verifier: EXPECTED = compare.summary(case, baseline) computed from the case's runs.json files; no model.
  - Difficulty: PR's Codex pilot 10/10 right, 6.2 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 all on real exports (run_ids, model deepseek-v4-flash, full coverage metrics). Substance: 001 retries; 002 pooled trials; 003 unscored worker_error cases; 004 separate reference batch, nanoagent baseline; 005 no retries; 006 is 003's trial 1 after a rerun (attempt 4 now passes, 7 retries); 007 single harness; 008 mixed batches, base baseline; 009 stop as baseline; 010 six exports. Weak: 007's three files are byte-identical to 010/reference/trial1-3, so 007's answer equals 010's nanoagent line (passed 9/9, input 23056, output 4502, time 51.9 s); 001 = 010/variants/trial1, 008/ours = 002/trial2, 009 = 004/astra/trial2 (checked with cmp). 006 reuses 003's run_ids with added attempts. Only 003 and 006 have unscored or rerun cases that matter; no case has a harness with 0 scored cases.
- New problems: SKILL.md's example answer (`rush astra --variant base: passed 8/9, unscored 0, input 24742, output 4534, time 55.2 s` and `stop: passed 9/9 ... input 15475, output 4007, time 46.6 s`) is case 010's data: those fields match 010's expected lines exactly, only the vs-baseline differs. runs.json carries a stray `"_": "step2_submit_run.RunsReport"` key. `./run.sh check task=harness-run-comparison` fails only on the expected 001-005 count; summary() computes all ten EXPECTED without error.
- **Suggested decision: revise-needed** — move from new to revise-needed: rules and verifier are fine, but replace the duplicated exports in 007/001/008/009 with distinct trials or benchmarks (and add one with a harness that has no scored case), and change the SKILL.md example to numbers that are not any case's answer.
