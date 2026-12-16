# [ ] crossword-grid-numbering

**Decision: Drop. Crosswords are not a common puzzle, and the task is not clear: it does not solve the puzzle, it only puts the clue numbers on an empty grid, a step every crossword-making tool does automatically, so no one would ask for it**

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, crosswords

Skill summary: Given an empty crossword grid of white and black squares, it puts the clue numbers on the grid the way every newspaper does (going row by row, each square where an across or down answer starts gets the next number) and lists every across and down clue number with how many letters its answer has

Background (non-technical general description): People who make crosswords, from newspaper setters to someone making a small one for an office newsletter, first draw the pattern of black and white squares. Before writing clues they need the clue numbers: every crossword numbers its squares the same way, so "3 Down" always means the same square. They also need to know how many letters each answer has, so they can pick words that fit

## [ ] Task prompt

- Example: I'm making a 5x5 mini for our office newsletter. Every square is white except the top-left and bottom-right corners, which are black. How do the clues get numbered, and how long is each answer?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who makes crosswords can use it, and it can work together with other puzzle skills
- Unique and specific to the task prompt: No
  - Reason: It works for any crossword grid
- Reasonable: No
  - Reason: Crosswords are not a common puzzle, and numbering an empty grid is a step crossword-making tools do automatically
- Why this specific skill: It fixes what an entry is (two or more white squares) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the numbers and lengths the prompt asks for. The expected answer is computed by number in grid.py from the grid file (use case 001 is typed from the prompt's words and matches). The Across and Down lines are stated in the skill
- Too vague, what it would miss: Not too vague; both lines are compared exactly, so one wrong number or length is rejected
- Corner cases: Lines are compared with no whitespace normalizing, so extra spaces are rejected; a grid with no across entry would expect "Across: " which a stripped reply never matches, but no case has one

Feedback from human on verifiers:

TBA
