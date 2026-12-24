# [ ] gapmap-venn-regions

**Decision: Mergeable into gapmap-concept-normalize, which is kept as the base of the merge (in [technical/gapmap-concept-normalize.md](../../appendix/stale/feedback/technical/gapmap-concept-normalize.md): valuable but too technical for the release). Another step of the same job, a literature review (evidence gap map), by the same author: sorting a review's papers into the regions of a three-circle Venn diagram of their topics, to show where research overlaps and where it is missing; all the GapMap steps can be merged later into one literature-review helper skill. The author gets credit**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, paper tagging

Difficulty: TBA
  - Reason: TBA

Skill summary: It sorts a tagged list of papers into the seven regions of a three-circle Venn diagram for three chosen tags, to show where research overlaps and where it is missing

Background (non-technical general description): A Venn diagram of three overlapping circles has seven regions, showing which items share which of three labels. Researchers use this to see where a literature overlaps across three topics and where nothing has been written, which is a common way to spot research gaps. The task sorts tagged papers into those regions

## [ ] Task prompt

- Example: For the lit review chapter of my thesis I want a three-circle Venn figure from my reading list, which is attached with my tags. The circles are nlp, speech and deep learning, in that order. Which papers go in which part?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the researcher's papers.csv with its Paper and Tags columns
    - Why bundle: Anyone with a tagged paper list can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any three tags on any tagged paper list
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Tags must match as whole strings and regions are named in the person's order
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the seven regions the prompt asks for. The expected lines come from a solver in verifiers/ (rules.py regions) run on the case's papers.csv with the three tags from the prompt. The seven line layout is in the skill's Output format
- Too vague, what it would miss: Not too vague; every region's ids must match exactly, so a loose tag match such as llms for llm fails
- Corner cases: None found; ids are sorted by the verifier and the skill says sheet order, but all five sheets list ids in ascending order, and a paper with an empty Tags cell is left out as the skill says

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
