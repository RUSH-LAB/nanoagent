# [ ] concept-gap-detection

**Decision: Revise. The idea is real, but the data is not: the topic tags and the meaning numbers come from an invented lab tagger, so closely related topics such as few-shot and zero-shot learning share no paper at all. Rebuild it on real data, for example the topics a real public index such as OpenAlex gives real papers, and meaning vectors from a real, pinned embedding model, so the gaps it finds are believable**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, research papers

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a file listing research topics, each with the papers that mention it and a list of numbers standing for its meaning, it finds pairs of topics that are each in many papers and close in meaning, yet almost never in the same paper, as possible research gaps; the user sets the three cut-offs (how many papers, how close, how little overlap)

Background (non-technical general description): When writing a survey or a grant, researchers like to point at research gaps: two topics that are both popular and clearly related, but that almost nobody has studied together, which suggests new work to do. One way to find them is to count papers: how many papers mention each topic, how many mention both, and how similar the two topics are in meaning

## [ ] Task prompt

- Example: I'm writing the related work for a survey and want to point at some gaps. I ran our concept tagger over a sample of ACL Anthology papers, output attached. What I have in mind: both concepts in at least 10 papers, embeddings at cosine 0.8 or more, and a Jaccard over their papers of 0.03 at most. Which pairs does that give?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the tagger's concepts.jsonl with its integer embeddings, and uses the skill's own nesting rule for names
    - Why bundle: Anyone looking for research gaps can use it, and it can work together with other literature skills
- Unique and specific to the task prompt: No
  - Reason: It works for any concepts.jsonl and any three settings
- Reasonable: No
  - Reason: Finding gaps is a real part of writing related work, but the tags and meaning numbers are invented, so the gaps found are not real
- Why this specific skill: The answer depends on the exact cosine, Jaccard and name nesting rules in the skill
- Could other common skills do it: No
  - Reason: Other skills would not know how names are normalized and nested, or that comparisons are exact, so borderline pairs would differ

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pairs the prompt asks for. The expected list is computed in gaps.py and rule.py with exact fractions from each concepts.jsonl, and only the three settings are typed from the prompt (they match). The a | b lines and the sort are stated in the skill
- Too vague, what it would miss: Not too vague; it rejects any extra pair, any missing pair and a wrong order
- Corner cases: None found; a value exactly at a setting counts, and "none" is expected when no pair fits

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yi10): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py), each with a concepts.jsonl from GapMap's tagger; the skill and solver are not changed
- Review points it touches: Decision (revise: rebuild on real data such as OpenAlex): staff has since rebuilt the task on OpenAlex keywords and WordLlama embeddings (d62b4a9e6, 82ffe3d11); the PR's cases use the tagger data the review rejected and the solver's old signature, so verifier_006–010 fail on the branch (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py). Verifier: the new verifiers cannot compute EXPECTED with the rebuilt solver
- Your update:

### PR #84 (ishity, yi10): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py), each with a concepts.jsonl from GapMap's tagger; the skill and solver are not changed
- Review points it touches: Decision (revise: rebuild on real data such as OpenAlex): staff has since rebuilt the task on OpenAlex keywords and WordLlama embeddings (d62b4a9e6, 82ffe3d11); the PR's cases use the tagger data the review rejected and the solver's old signature, so verifier_006–010 fail on the branch (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py). Verifier: the new verifiers cannot compute EXPECTED with the rebuilt solver
- Your update:
