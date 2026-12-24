# [ ] lsh-markdown-auditor

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../../appendix/stale/feedback/technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: checking that every Python code example in a Markdown document is valid code; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into lsh-ast-canonicalizer (technical), one step of the lsh copied-code checker | Still holds. PR #52 added cases only, and the job (syntax-check the Python fences of a Markdown file) did not change |
| Task prompt | Natural ("Before I publish sorting.md, can you check which of its Python snippets actually parse?") | Natural. For example, 009: "TA here. Students say they get errors when they copy code out of the lab 6 handout. Check every Python block in it please." None of the five prompts states the output format |
| Skills | Fence rules, which blocks count (first word `python`), how error lines are mapped, four answer forms | Unchanged (`skill/check-python-snippets/SKILL.md` is not in the diff) |
| Verifier | Code computes it from the case's .md (reference.py `compile` with PyCF_ONLY_AST) and compares exact lines | Code unchanged. Each of verifier_006.py–010.py calls `answer(case, file)` on the case's own .md. Every rule the new cases depend on (info text after `python`, closing fences with spaces after them or a longer fence, `PYTHON`, 2-space indents, a block left open at the end) is stated in the skill |
| Use cases | 001-005 | 001-010. 007–010 each test something new: 007 `python title="models.py"` fences, where an unclosed block runs on to the next `python title=` fence (25 → syntax error on line 39); 008 Python 2 `print` and `except IOError, e` (three errors); 009 list-indented fences at 3 and 2 spaces and a final block that is never closed; 010 `~~~PYTHON` closed by `~~~~`, a closing fence with trailing spaces, and a `toml` block. The documents are realistic and do not follow a template. 006 is weak (see below) |
| Difficulty | TBA | Same as 001-005: each case mostly tests whether the model applies a fence rule exactly. 009 (mixed indents plus an unclosed final block) and 007 (a fence that is mistaken for a close) are the hardest |

- Open points from the staff review:
  - Verifier lower-cases answers and normalizes whitespace: still open (snippets.py:39). It is harmless.
  - A tab after a closing fence still closes the block in the code, but the skill says spaces only: still open (reference.py:67 tests `not ends[3].strip()`). No case hits it.
  - Syntax-error line numbers depend on the verifier's Python version: still open in principle. The new cases' errors are one-line errors (Python 2 `print`, `except X, e`), so their lines are stable.
  - A SyntaxError with no line number crashes `answer`: still open (reference.py:40 returns the message without "line N", and snippets.py:23 `re.match(...)[1]` then fails). No case hits it.
- New problems:
  - 006 (pathlib-post.md) has only `py`, `pycon` and `console` fences, so the expected answer is `none`. But its block at line 56 really is broken (line 61 `target.write_text(render(page.read_text())` is missing a `)`), and the user asks "tell me whether any of them are broken". The verifier rewards answering that nothing needs checking and marks the helpful reply (line 61 is broken) wrong. The skill's "`py` is not checked" rule conflicts with the user's goal here. Either drop or recast the case, or give the snippet no error so the case only tests the `py` rule.
- **Suggested decision: mergeable**: The decision and its reason still hold, and 007–010 add real variety. Fix 006 before the merge.
