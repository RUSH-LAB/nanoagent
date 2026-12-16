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
