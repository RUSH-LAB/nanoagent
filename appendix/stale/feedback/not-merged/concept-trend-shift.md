# [ ] concept-trend-shift

**Decision:**

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:

## Updates from student PRs

### PR #70 (rachelyin17, yi10): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: new task: skill concept-share-shift (which concepts grew or shrank most at a venue between two periods, as a share of its papers, from the Anthology BibTeX and the concept tagger's output), env/, solver verifiers/trend.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces the dropped lsh-similar-pairs
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the trial merge. The input is the same GapMap concept tagger's output that the reviews of concept-cooccurrence-query and concept-gap-detection rejected as an invented tagger
- Your update:

### PR #84 (ishity, yi10): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: new task: skill concept-share-shift (which concepts grew or shrank most at a venue between two periods, as a share of its papers, from the Anthology BibTeX and the concept tagger's output), env/, solver verifiers/trend.py, cases 001–010 with their starting files and verifiers/verifier_001–010.py; the PR says it replaces the dropped lsh-similar-pairs
- Review points it touches: All fields are new. Verifier: the 10-case check passes on the trial merge. The input is the same GapMap concept tagger's output that the reviews of concept-cooccurrence-query and concept-gap-detection rejected as an invented tagger
- Your update:
