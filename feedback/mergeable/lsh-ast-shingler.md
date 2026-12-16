# [ ] lsh-ast-shingler

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: turning a Python file into counts of small overlapping pieces of its structure, a profile for comparing code; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, near-duplicate detection

Difficulty: TBA
  - Reason: TBA

Skill summary: It turns a Python file into counts of small overlapping pieces of its structure, a profile that ignores names so similar code can be spotted

Background (non-technical general description): Near-duplicate detection, used for example to spot copied programming assignments, compares files by small overlapping pieces called shingles. Here the pieces come from a Python file's syntax tree, so the comparison ignores names and formatting. This is one step in a plagiarism detection pipeline

## [ ] Task prompt

- Example: I'm building a near-duplicate checker for intro CS homework. Can you compute the AST 3-shingles of the attached fizzbuzz submission and save them as shingles.csv?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows the dedup pipeline's own way of cutting a syntax tree into shingles, including which nodes it leaves out and the order it walks them in
    - Why bundle: Anyone building a near-duplicate code check can use it, and it works together with the other steps of an LSH pipeline
- Unique and specific to the task prompt: No
  - Reason: It works for any Python file and any k, not just this prompt
- Reasonable: Yes
  - Reason: Near-duplicate detection of homework or code clones is a real need
- Why this specific skill: The shingle list depends on the pipeline's own node rules, such as dropping Load, Store and Del and walking fields in ast order
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know which nodes to leave out, the walk order or the CSV layout, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the shingles.csv the prompt asks for. The expected rows are computed from the case's own .py file by the solver in shingles.py (ast.parse, preorder walk, Counter in first-occurrence order), not pasted. The header and row order it enforces are both in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every shingle row and count exactly, in order (shingles.py:46-54)
- Corner cases: Blank lines are ignored and rows are compared as parsed CSV, so a CRLF file passes. The expected node names come from the Python that runs the verifier, while the skill says 3.13, so a different version could change node names. Otherwise none found

Feedback from human on verifiers:

TBA
