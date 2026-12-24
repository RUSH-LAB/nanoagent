# [ ] gapmap-rater-agreement

**Decision: Mergeable into gapmap-concept-normalize, which is kept as the base of the merge (in [technical/gapmap-concept-normalize.md](../../appendix/stale/feedback/technical/gapmap-concept-normalize.md): valuable but too technical for the release). Another step of the same job, a literature review (evidence gap map), by the same author: measuring how much the review team's raters agree on the gaps (Fleiss' kappa, a standard statistic); all the GapMap steps can be merged later into one literature-review helper skill. The author gets credit**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, inter-rater agreement

Difficulty: TBA
  - Reason: TBA

Skill summary: It measures how well chosen raters agree on research-gap ratings and gives each gap's majority label and whether the raters were unanimous

Background (non-technical general description): When several people independently label the same items, researchers measure how far they agree, since a study's labels are only trustworthy if the raters are reasonably consistent. Fleiss' kappa is a standard statistic for agreement among more than two raters. Here the raters judge whether proposed research gaps are novel, as part of checking a gap-finding tool

## [ ] Task prompt

- Example: We had three people rate the first batch of research gaps GapMap proposed, just novel or not_novel this round. The rating sheet is attached. How well do they agree? I need Fleiss' kappa for the write-up.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads GapMap's own ratings sheet with its rater columns and labels
    - Why bundle: Anyone who runs a rating study can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any ratings sheet, any chosen raters and any labels
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Kappa on complete gaps only, as an exact fraction, with the majority and unanimous rules, is this skill's own method
- Could other common skills do it: No
  - Reason: Fleiss' kappa is known, but how blanks and ties are handled and the exact fraction output are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the kappa and the per gap results the prompt asks for. The expected lines come from a solver in verifiers/ (rules.py agreement) run on the case's ratings.csv with the raters and labels from the prompt. Every line in the answer is in the skill's Output format
- Too vague, what it would miss: Not too vague; the complete gap count, votes, kappa fraction and every gap line must match exactly
- Corner cases: A kappa of exactly 0 would be expected as 0/1 (rules.py gcd), so a reply of 0 would fail, though the skill asks for a reduced fraction. Case 001 and 004 do not name the raters, so the verifier assumes R1 to R3

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yt52): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); the skill and solver are unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the new verifiers use the existing solver; the 10-case check passes. Decision (mergeable into gapmap-concept-normalize): unchanged by this PR
- Your update:

### PR #84 (ishity, yt52): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); the skill and solver are unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the new verifiers use the existing solver; the 10-case check passes. Decision (mergeable into gapmap-concept-normalize): unchanged by this PR
- Your update:
