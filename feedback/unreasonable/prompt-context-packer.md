# [ ] prompt-context-packer

**Decision: Drop. Developer-only work inside an AI tutoring pipeline; choosing the examples with the most similarity under a length limit is the textbook knapsack exercise any model can code without the skill, and the prompt template, the token counting rule and the examples are the made-up team's own**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, prompt construction

Skill summary: It chooses which worked examples to put into a prompt for an AI model so they are as relevant as possible while the prompt stays within a length limit, and writes out the finished prompt

Background (non-technical general description): Many AI tutoring and coding assistants add similar worked examples to a prompt so the model can answer better, but a prompt can only hold a limited amount of text, measured in tokens. The people building these systems need to choose which retrieved examples to include so that the prompt stays within budget and is as helpful as possible

## [ ] Task prompt

- Example: One more for the tutoring queue: q07, from a beginner. The retriever output is attached. The model we use for beginners has a small context, so the full prompt can't go over 530 tokens, and keep the usual 0.15 similarity floor. Save it with the others and tell me which examples made it in.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the tutoring pipeline's own prompt template, token counting rule and file location
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any query, level, budget and retrieved.json
- Reasonable: No
  - Reason: It is developer-only work and a textbook knapsack exercise with a made-up prompt template
- Why this specific skill: The template, the token regex and the rule for picking and ordering examples are written only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the template or how tokens are counted, and a greedy pick would fail the best-combination rule

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the prompt file and the answer the prompt asks for. The expected file and lines come from packer.py, which tries every combination of the allowed examples, and it raises if the best one is not unique. The template, order and token rule are all stated in the skill
- Too vague, what it would miss: Not too vague; the file is compared byte for byte with the expected text, and the examples and token count must match
- Corner cases: The best sum uses similarities rounded to thousandths, so a candidate with more decimals could pick a different winner than the exact sum. The floor test is a float comparison, as in the skill. The file is read as text, so a Windows line ending would pass

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #48 (aneesha2500, an127): Tasks of an127: cases 006-010 for four tasks, a rounding fix, and new task harness-run-comparison
- Merged: yes
- What changed: added use cases 006-010 (queries q01, q02, q06, q08, q09 at new budgets and floors, with their retrieved.json files and verifier_006.py-010.py using the existing packer.py). Skill, cases 001-005 and packer.py unchanged.
- Review points it touches:
  - Decision (drop: developer-only, textbook knapsack, made-up template): not addressed; the task is the same, with five more cases.
  - Verifier, Corner cases: unchanged; new cases have two candidates exactly at the 0.174 floor with equal similarity, a budget where nothing fits, and greedy picks that are not the best.
  - Difficulty: PR's Codex pilot 10/10 right, 7.5 mean tool calls.
- Your update:
