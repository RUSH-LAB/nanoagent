# [ ] lsh-ast-canonicalizer

**Decision: Technical, merge later. Valuable but too technical for the released set: one step of a copied-code checker (renaming a Python file's variables and functions to plain numbered names so copies with different names look the same). The five lsh tasks by this author together make one copied-code checker, such as "here are 30 student submissions, which pairs look copied?": name-neutral code, structure profiles, fingerprints, matching fingerprints, plus checking a document's code examples. It is the base the other lsh tasks in [mergeable/](../mergeable/) merge into. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, plagiarism detection

Difficulty: TBA
  - Reason: TBA

Skill summary: It renames the variables and functions in a Python file to plain numbered names, so two copies of the same code with different names look identical, which helps catch copied code

Background (non-technical general description): Instructors and code-review teams look for copied code, and copiers often just rename variables and functions to hide it. Normalising the names to a neutral standard form makes such copies line up so they can be compared. This is a step in a plagiarism or near-duplicate code detection pipeline for Python

## [ ] Task prompt

- Example: Could you normalize the variable and function names in word_count.py? It's in this folder. I want to compare it against a few other versions of the script later.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The renaming follows one convention (func_N and var_N by first appearance, keeping classes, imports and dunder names) so that files can be compared
    - Why bundle: Anyone who compares code for copying or clones can use it, and it can work together with other code-analysis skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Python file
- Reasonable: Yes
  - Reason: Graders and clone detectors compare code with the names removed
- Why this specific skill: The scoping rules and the numbering order are exact, and they are only written in the skill
- Could other common skills do it: No
  - Reason: A general rename would change attributes or keywords or number the names in another order, and the exact rules exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the saved _canonical.py files, as the prompts ask, and the expected text is computed from the original files by canonical.py, which follows the skill's scope and numbering rules. But case 2 also asks which files come out the same and the reply is not checked, and it ignores blank lines, trailing spaces, line endings and a BOM, which the skill says to keep exactly
- Too vague, what it would miss: It would accept a canonical file with blank lines removed or moved, or with trailing spaces or line endings changed, and a reply that does not say which of the three files match in case 2
- Corner cases: lines() in renamed.py drops blank lines and trailing spaces before comparing, so a file that lost its blank lines passes. No case tests the stop-and-say-so rule (invalid Python or an existing var_3), since canonical() would raise for such a file

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #52 (omar-dajani, od20): Add use cases 006-010 to the five lsh tasks
- Merged: yes
- What changed: added use cases 006-010 (canonicalizing a teacher's grading script, log_summary.py, api_helpers.py for slides, handlers.py against handlers_backup.py after a rename pass, a library volunteer's loans.py; files and verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged; each new verifier computes EXPECTED with the existing solver from the case's own files.
- Review points it touches:
  - Decision (technical, merge later; base of the lsh group): unchanged; five more cases.
- Your update:
