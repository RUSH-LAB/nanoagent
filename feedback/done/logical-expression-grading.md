# [ ] logical-expression-grading

Author: fancasey
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, logic quiz grading

Difficulty: Medium
  - Reason: An answer passes only if it agrees with the key on every combination of inputs, which needs a full true-or-false table rather than a look; a wrong answer needs a careful search for the fewest changes under the rubric's list; and the agent must read the expressions in the right order of operations (NOT, then AND, then XOR, then OR) and catch unreadable answers

Skill summary: A teaching assistant marks one question of a logic quiz, where students wrote a true-or-false rule such as "the door unlocks when the badge is valid and the visitor is staff or escorted" as an expression like B AND (S OR E); it passes every answer that means the same as the key, however it is written (for example (E OR S) AND B), and for each wrong answer says how many small changes, under the course's rubric, would fix it (B AND (S AND E) is 1 change away: AND should be OR), or that it cannot be read (an unclosed bracket)

Background (non-technical general description): Introductory computer science and logic courses quiz students on writing rules with AND, OR, NOT and XOR. The same rule can be written in many ways, so a teacher cannot easily tell by eye whether an answer full of NOTs means the same as the key. Teachers and teaching assistants mark these quizzes, and a fair grade also shows how close a wrong answer was

## [ ] Task prompt

- Example: My co-TA and I are splitting the marking of last week's logic quiz and I took question 1, the lab door one. The answer key and the quiz site's export of everyone's answers are attached. How did each student do on it?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It grades by this course's own rubric, the fewest structural edits (variable, operator, NOT, added operand, regrouping), and reads the quiz site's key and export files
    - Why bundle: Any instructor who marks logic quizzes can use it, and it can work together with other grading skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question and any class's export, not just question one to five here
- Reasonable: Yes
  - Reason: Instructors need to see which wrong answers are close and which are unreadable
- Why this specific skill: The list of what counts as one edit and the precedence rules are the skill's own
- Could other common skills do it: No
  - Reason: Other skills cannot know what counts as one edit, so they could say pass or fail but not the edit count

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each student's pass, edit count or unreadable, which is what the prompts ask. The expected lines come from minimum_edits in logic.py, a breadth-first search over the skill's edits, run on each response from responses.csv against the key's truth table. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every student's line is compared exactly, including the number of edits
- Corner cases: The grades in all 5 cases look like what a teacher would give: in case 001, (B AND S) OR (B AND E) and (E OR S) AND B pass for the key B AND (S OR E), B AND S OR E (missing brackets) and B AND (S AND E) are 1 edit away, and B AND (S OR E with an unclosed bracket is unreadable; wrong answers are 1 or 2 edits away. logic.py calls an answer longer than 512 characters unreadable, which the skill does not say, but no response is that long. A short csv row would give None for the answer and crash rather than count as blank, but the exports have every cell

Feedback from human on verifiers:

TBA
