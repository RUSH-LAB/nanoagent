# [ ] gapmap-rater-agreement

**Decision: Mergeable into gapmap-concept-normalize, which is kept as the base of the merge (in [technical/gapmap-concept-normalize.md](../technical/gapmap-concept-normalize.md): valuable but too technical for the release). Another step of the same job, a literature review (evidence gap map), by the same author: measuring how much the review team's raters agree on the gaps (Fleiss' kappa, a standard statistic); all the GapMap steps can be merged later into one literature-review helper skill. The author gets credit**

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
