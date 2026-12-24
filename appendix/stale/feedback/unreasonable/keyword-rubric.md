# [ ] keyword-rubric

**Decision: Drop. Exact-word matching against a keyword list with an invented 1-to-4 score is a general coding exercise, and its strict rules give answers a teacher would call wrong (Lee's "It stacks up calls and pushes them" scores the minimum, the same as a blank answer, because "stacks" and "pushes" are not the exact words)**

Author: fancasey
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, answer grading

Skill summary: It scores short written answers against a teacher's keyword rubric, where each group of acceptable phrases counts equally, and turns the matches into a grade

Background (non-technical general description): Teachers often grade short written answers by checking whether they mention required key terms, a keyword rubric that gives a score based on how many expected ideas appear. This is a common way for instructors or teaching assistants to grade quickly and consistently

## [ ] Task prompt

- Example: Can you score these four recursion answers with my keyword rubric? It has three groups, equal weight: "stack", then "push" or "pushed", then "base case".

  Jordan: Each call gets pushed on the stack until we hit the base case.
  Priya: Recursion uses a stack. Calls push frames.
  Sam: The function calls itself until the base case returns.
  Lee: It stacks up calls and pushes them.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The scoring follows one teacher's keyword rubric scheme: equally weighted groups, all-of and none-of phrases, whole-word matching and a score from 1 to 4
    - Why bundle: Any teacher who scores short written answers can use it, and it can work together with other grading skills
- Unique and specific to the task prompt: No
  - Reason: It works for any short answers and any keyword rubric, not just these students
- Reasonable: No
  - Reason: Exact-word matching is a general coding exercise, and it fails answers a teacher would accept
- Why this specific skill: The exact matching rules (case folding, accents kept, whole words only, a none-of phrase cancelling an alternative) are the skill's own
- Could other common skills do it: No
  - Reason: The matching rules and the score formula exist only in the skill, and a general scorer would match on substrings or ignore the none-of phrases

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one "student: score" line per answer in order, as the prompt asks. The expected scores are computed by scoring.py from the rubric and the answers (pasted from the prompt in cases 1, 3 and 5, read from answers.csv and responses.json in cases 2 and 4). The line format is in the skill's Output format, but the check parses the score as a number, so 2.50 passes where the skill says a plain exact decimal
- Too vague, what it would miss: Not too vague; it compares every student's id and score exactly and the number of lines
- Corner cases: Expected lines are written with :g in grades.py, which keeps 6 significant digits, so a rubric with a repeating decimal such as 7 groups would reject the exact value the skill asks for; none of the five cases has one (3, 4 and 8 groups give exact decimals)

Feedback from human on verifiers:

TBA
