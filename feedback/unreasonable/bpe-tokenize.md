# [ ] bpe-tokenize

**Decision: Drop. No real user does this by hand: running the saved tokenizer gives the answer directly, so it is just the tokenizer's job**

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, text tokenization

Skill summary: It splits a piece of text into the word pieces (tokens) a language model would see, by following a saved tokenizer's rules by hand, and gives each piece and its number

Background (non-technical general description): Language models do not read raw text but pieces called tokens, and byte-pair encoding (BPE) is a common way to define them: it starts from single characters and repeatedly merges the most frequent adjacent pairs, learning a vocabulary. Hugging Face is a popular platform and library for AI models whose tokenizers are saved as a standard tokenizer file. Students and engineers check tokenization by hand to understand or debug it

## [ ] Task prompt

- Example: For my NLP homework we had to train a BPE tokenizer with 10 merges on the textbook corpus (low five times, lower twice, newest six times, widest three times). I've attached mine. What tokens and ids does it give for "lowest newer wider low"? I want to check what I worked out by hand.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who works with tokenizers can use it, and it can work together with other NLP skills
- Unique and specific to the task prompt: No
  - Reason: It works for any BPE tokenizer.json with a Metaspace pre-tokenizer
- Reasonable: No
  - Reason: No real user needs an agent to tokenize text by hand; the tokenizer itself does it
- Why this specific skill: It pins the merge order, the unknown token rule and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every token and id. The expected answer is computed from the case's tokenizer.json by a BPE encoder in bpe.py (tokens.py:17-28), with the text typed in each verifier from the prompt. Every rule and the "token id" line format are in the skill
- Too vague, what it would miss: Not too vague; it compares every token and id in order
- Corner cases: A character the vocabulary lacks (case 003 has "café") gives one <unk> per symbol; this is stated in the skill. If the é is typed as a base letter plus an accent in the prompt it would be two symbols, and the verifier text would not match. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, rl165): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: no, for this task: staff removed it from tasks/, and the merge of #78 keeps that removal (the PR only added cases 006–010, which would re-create the folder with no skill); the rest of #78 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) for a task staff already removed from tasks/
- Review points it touches: Decision (drop: running the saved tokenizer gives the answer): not addressed; its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:
