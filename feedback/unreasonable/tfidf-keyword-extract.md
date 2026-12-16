# [ ] tfidf-keyword-extract

**Decision: Drop. Textbook TF-IDF on a reading list is an intro NLP coding exercise (the prompts ask for it by name), and the exact answer depends on the author's own text cleaning (its own plural rule and stopword list), so any other reasonable TF-IDF fails; a researcher wanting a topic's vocabulary has no need for an exact top 10. It is also the same setup as the author's other tasks (concept-gap-detection, concept-cooccurrence-query, gap-backtest, lsh-similar-pairs): a tagged list of paper abstracts with a textbook text-analysis formula on top**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, text analysis

Skill summary: Within a tagged reading list, it finds the words that are typical of one topic's papers but rare in the rest of the list

Background (non-technical general description): TF-IDF is a standard text-analysis method that scores a word as distinctive when it is frequent in one group of documents but rare across the whole collection. Researchers and lab members use it to summarize what a topic's papers are about, here in a reading list of research paper abstracts

## [ ] Task prompt

- Example: I keep a tagged reading list of ACL papers and exported it, it's attached. For the related-work section I want the words that set our question answering papers apart from the rest of the list, over everything I have from 2018 and 2019. Can you give me the top 10 by TF-IDF?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows the lab's own tokenization, stopword list and scoring choices, and its CSV export format
    - Why bundle: Any researcher with a tagged reading list can use it, and it can work together with other literature skills
- Unique and specific to the task prompt: No
  - Reason: It works for any topic, year range and k on any reading list in this format
- Reasonable: No
  - Reason: A textbook TF-IDF coding exercise whose answer depends on the author's own text cleaning
- Why this specific skill: The ranking depends on the lab's exact tokenization, the stopword list and document frequencies taken from the whole list
- Could other common skills do it: No
  - Reason: A general TF-IDF recipe would tokenize, stem and weigh differently, and the stopword list and the whole-list document frequency rule exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the paper count and the top k terms the prompt asks for. The expected answer is computed by keywords.py with rule.py from the case's reading list in 40 digit Decimal arithmetic. The Papers and Terms lines are stated in the skill
- Too vague, what it would miss: Not too vague; it compares the paper count and the whole ordered term list exactly
- Corner cases: A model that computes scores in floating point could swap two terms whose scores are very close at the k-th place; the verifier uses exact Decimal. None found otherwise

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #70 (rachelyin17, yi10): gapmap tasks: cases 006–010 (Yin Min Thant, yt52; team with Yuri Ishitoya)

- Merged: no: its cases 006–010 of concept-gap-detection call that task's solver as it was before the staff rebuild on OpenAlex data, so on a trial merge they fail (`TypeError: 'PosixPath' object is not iterable` in verifiers/gaps.py), and fixing them would mean changing the student's cases or the staff's rebuild. (It also adds cases to concept-cooccurrence-query, gap-backtest and gapmap-benchmark-report, which staff removed as drops.)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (reading_list.csv files); the skill and solver are unchanged; per the PR, 006–010 were rebuilt after a pilot every harness solved
- Review points it touches: Decision (drop: textbook TF-IDF, answer depends on the author's own text cleaning): not addressed; the skill and its cleaning rules are unchanged. Verifier: the 10-case check passes on the trial merge
- Your update:

### PR #84 (ishity, yi10): GapMap (yt52, yi10): claude-lsh, MinHash LSH skill retrieval for Claude Code, with ablation claude-format

- Merged: no: its task changes are exactly those of #70 (same failures as #70). Its own part is two Claude Code variants (harnesses/claude-lsh, whose find_skill tool falls back to comparing every skill when no LSH bucket matches, and harnesses/claude-format), the model openai/gpt-oss-120b on provider crusoe in benchmark/run.py and config.yaml, and reports/yi10, reports/yt52
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (reading_list.csv files); the skill and solver are unchanged; per the PR, 006–010 were rebuilt after a pilot every harness solved
- Review points it touches: Decision (drop: textbook TF-IDF, answer depends on the author's own text cleaning): not addressed; the skill and its cleaning rules are unchanged. Verifier: the 10-case check passes on the trial merge
- Your update:
