# [ ] gap-backtest

**Decision: Drop. Same job as concept-gap-detection by the same author, with only a year filter added (find the gaps up to one year, then count the papers after it), so it adds nothing new; it also uses the same invented tagger data**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, research gap analysis

Skill summary: It tests whether a "research gap" finder would have predicted the future: pretending it is a past year (say 2019), it finds the gaps using only papers up to then (pairs of popular, related topics that almost no paper covered together), then checks which of those pairs many papers did go on to cover together afterwards

Background (non-technical general description): A research gap is two popular, related topics that almost no paper has studied together yet, which suggests new work to do. To show that a method for finding gaps is any good, researchers look back in time: they find the gaps as of an older year, using only the papers published by then, and check whether researchers later did write papers on those pairs

## [ ] Task prompt

- Example: Reviewer 2 says we never showed our gap finder can predict anything, so I want to backtest it. Pretend it's the end of 2019 and look only at papers up to then: each concept needs 20 or more papers, a pair needs a cosine of at least 0.7, and their papers can overlap by a Jaccard of 0.01 at most. How many gaps does that give, and which of them did people go on to write about together, in 5 or more papers after 2019? The tagger output and paper years are attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads GapMap's own concepts.jsonl and papers.csv and uses its definition of a gap
    - Why bundle: Anyone with a concept tagger's output can use it, and it can work together with other research skills
- Unique and specific to the task prompt: No
  - Reason: It works for any cutoff year and settings, not just these five prompts
- Reasonable: No
  - Reason: It repeats concept-gap-detection with only a year filter added
- Why this specific skill: The gap definition (well covered, close in meaning, not nested, rarely together) and the closing count are GapMap's own
- Could other common skills do it: No
  - Reason: The name nesting rule and the exact cosine and Jaccard tests exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the gap count and the closed gaps the prompt asks for. The expected answer comes from a solver in verifiers/ (backtest.py with rule.py) run on the case's own files, with the settings copied from each prompt. But the verifier sorts the gap lines by the pair of names as a tuple, while the skill says to sort the lines in plain character order
- Too vague, what it would miss: Not too vague; the gap count and every closed pair must match exactly
- Corner cases: Sorting differs for names where one is the start of the other followed by a space, such as machine translation and machine translation evaluation: backtest.py sorts the pairs as tuples, while sorting the lines as text puts the longer name first, so a correct text sort could be rejected. It also accepts spacing variants around the bar that the skill does not allow

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yi10): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a repeat of concept-gap-detection with a year filter, on the invented tagger data): not addressed; its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:

### PR #84 (ishity, yi10): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a repeat of concept-gap-detection with a year filter, on the invented tagger data): not addressed; its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:
