# [ ] gapmap-concept-clusters

**Decision: Mergeable into gapmap-concept-normalize, which is kept as the base of the merge (in [technical/gapmap-concept-normalize.md](../../appendix/stale/feedback/technical/gapmap-concept-normalize.md): valuable but too technical for the release). Another step of the same job, a literature review (evidence gap map), by the same author: grouping the review's topics by similarity score, linking chains of similar pairs; all the GapMap steps can be merged later into one literature-review helper skill. The author gets credit**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, concept clustering

Skill summary: Given a list of research topics and a table of how similar each pair is (a score from 0 to 100, from the GapMap tool), it puts the topics into groups: two topics are in the same group when their score is at or above the cutoff the user picks, or when a chain of such pairs links them; for example, with a cutoff of 80, gru, lstm and rnn form one group, and sequence modeling (78 with lstm) stays on its own

Background (non-technical general description): GapMap is a tool for mapping what a body of research has and has not covered, built around the concepts that studies deal with. Concepts that are very similar in meaning are often grouped together so a map is not cluttered with near-duplicates. Researchers building such a map would do this grouping from similarity scores

## [ ] Task prompt

- Example: I've got these deep learning concepts: cnn, computer vision, convolution, gru, image classification, lstm, object detection, rnn, sequence modeling and speech recognition. GapMap's similar pairs for them are attached. Can you group them into clusters using a similarity cutoff of 80?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads GapMap's own similar_pairs.csv with its scores from 0 to 100
    - Why bundle: Anyone who groups items from pair scores can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any concept list, pair file and cutoff
- Reasonable: Yes
  - Reason: Grouping similar topics is a step of a literature review, kept to be merged with the other GapMap steps
- Why this specific skill: The cutoff counts a score equal to it, and repeated and self pairs are handled in a set way
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the clusters the prompt asks for. The expected clusters come from a solver in verifiers/ (rules.py clusters) run on the case's similar_pairs.csv with the concepts and cutoff from the prompt. Order of lines and concepts is free, as the skill says
- Too vague, what it would miss: Not too vague; it compares the exact set of clusters, so a wrongly merged or split cluster fails
- Corner cases: None found; a pair exactly at the cutoff counts, and a concept with no kept pair must still be on its own line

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
