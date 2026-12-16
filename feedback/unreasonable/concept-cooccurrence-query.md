# [ ] concept-cooccurrence-query

**Decision: Drop. Counting pairs of tags in a CSV is a general coding exercise any model can do without the skill, and the tag file comes from an invented lab tagger, not a real tool**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, research papers

Skill summary: Given a spreadsheet of papers, each tagged with a few topics (such as "machine translation" and "low-resource languages"), it counts how many papers share each pair of topics and lists the pairs that appear together in at least a given number of papers, leaving out a topic paired with its own subtopic

Background (non-technical general description): To see what a research field works on, researchers sometimes count which topics show up together in the same papers: if 40 papers are about both "large language models" and "question answering", those two topics go together. Each paper is first tagged with topics from a fixed topic list, where some topics sit under broader ones (for example "neural machine translation" under "machine translation"). Pairing a topic with its own broader topic says nothing new, so such pairs are left out

## [ ] Task prompt

- Example: I'm doing a co-word analysis of LREC 2020 for a workshop paper. I've attached our concept tagger's output for the proceedings and the taxonomy it tags with. Which concept pairs show up together in at least 4 papers?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the lab's own tagger CSV and taxonomy format, and skips pairs where one concept is the other's broader concept
    - Why bundle: Anyone doing a co-word analysis can use it, and it can work together with other literature analysis skills
- Unique and specific to the task prompt: No
  - Reason: It works for any tagged papers, taxonomy and threshold
- Reasonable: No
  - Reason: Counting tag pairs in a CSV is a general coding exercise, and the tag file comes from an invented lab tagger
- Why this specific skill: The pair counts depend on the taxonomy's broader links, which the skill says to exclude
- Could other common skills do it: No
  - Reason: Without the skill the agent would not know to drop topic and subtopic pairs or to count a repeated concept once, so the counts would differ

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pairs and counts the prompt asks for. The expected answer is computed in cooccur.py from each case's CSV files, with the threshold and year filter typed from the prompt. The line formats and ordering are stated in the skill
- Too vague, what it would miss: Not too vague; the pair count, every pair, every count and the order are compared exactly
- Corner cases: None found; the sort is plain character order as the skill says and a count equal to the threshold qualifies

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yi10): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (ACL Anthology data with GapMap's concept tags) for a task staff already removed from tasks/
- Review points it touches: Decision (drop: counting tag pairs is a general coding exercise; the tags come from an invented tagger): not addressed; the new cases use the same tagger output, and its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:

### PR #84 (ishity, yi10): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (ACL Anthology data with GapMap's concept tags) for a task staff already removed from tasks/
- Review points it touches: Decision (drop: counting tag pairs is a general coding exercise; the tags come from an invented tagger): not addressed; the new cases use the same tagger output, and its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:
