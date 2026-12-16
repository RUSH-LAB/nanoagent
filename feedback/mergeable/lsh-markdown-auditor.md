# [ ] lsh-markdown-auditor

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: checking that every Python code example in a Markdown document is valid code; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, markdown code blocks

Difficulty: TBA
  - Reason: TBA

Skill summary: It checks every Python code block in a Markdown document for code that won't run because of a syntax error or a code block that was never closed, and reports each problem by line

Background (non-technical general description): Documentation, tutorials and READMEs are often written in Markdown, with code examples placed in fenced code blocks. Documentation maintainers check that the Python examples are valid and that no code fence was left unclosed, so readers do not copy broken code

## [ ] Task prompt

- Example: Before I publish sorting.md, can you check which of its Python snippets actually parse?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It uses the project's own rules for which blocks count: only fences whose first word is python, and its own line numbering of errors
    - Why bundle: Anyone who publishes Markdown with code examples can use it, and it works together with other documentation checks
- Unique and specific to the task prompt: No
  - Reason: It works for any Markdown file, not just this prompt
- Reasonable: Yes
  - Reason: Checking snippets before publishing is a real need
- Why this specific skill: The fence rules, which blocks are checked and how the error line is reported come from the skill
- Could other common skills do it: No
  - Reason: A general Markdown or Python skill would not know which fence words count, how unclosed blocks are reported or the exact answer lines

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each Python block as the prompt asks. The expected lines are computed from the case's .md file by reference.py (compile with PyCF_ONLY_AST) in snippets.py, and the four line forms are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the fence line, ok, not closed and the error line of every block exactly
- Corner cases: Answers are lower-cased and whitespace-normalized before comparing (snippets.py:49), so "5: OK" is accepted. A tab after a closing fence still closes the block in the code, but the skill says only spaces. Syntax error line numbers come from the verifier's Python version, which can differ for unclosed brackets. A SyntaxError with no line number would crash the solver (snippets.py:30)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #52 (omar-dajani, od20): Add use cases 006-010 to the five lsh tasks
- Merged: yes
- What changed: added use cases 006-010 (Python blocks in markdown checked for syntax: a pathlib blog post, a dataclasses onboarding page, an old status-codes post moving to Python 3, a lab 6 handout, a contributing guide; files and verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged; each new verifier computes EXPECTED with the existing solver from the case's own files.
- Review points it touches:
  - Decision (mergeable into lsh-ast-canonicalizer, technical): not addressed; the task stays separate, with five more cases.
- Your update:
