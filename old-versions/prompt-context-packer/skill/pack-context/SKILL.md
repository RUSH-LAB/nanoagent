---
name: pack-context
description: Pick which retrieved worked examples go into a code-explanation prompt to get the most similarity within a token budget, and write the prompt file.
---

# Pack examples into an explanation prompt

You get a student's code, a query id (such as `q07`), the student's level (beginner, intermediate or advanced), the retrieved candidate examples (each with an id, a task description, a similarity and its code), the token budget for the whole prompt and a minimum similarity.

## Counting tokens

A token is a run of word characters or a single other non-space character: count the matches of the regex `\w+|[^\w\s]`. Count with code (a shell or Python), never by eye.

## The prompt

The prompt is made of parts joined by one blank line (`\n\n`), and the file ends with a single newline:

1. `# System`, a newline, the level's system text, a newline, then: `Similar examples from the course bank follow the student's code. Use them only for patterns and terminology; they are not the student's code.`
   - beginner: `You are a patient teaching assistant. The student is a beginner: use plain words, define every technical term, and walk through one small example input.`
   - intermediate: `You are a teaching assistant. The student is intermediate: explain the control flow, name the data structures used, and give the time complexity informally.`
   - advanced: `You are a teaching assistant. The student is advanced: be concise, give the algorithm, its time and space complexity in Big-O, and its edge cases.`
2. `# Student's code`, a newline, then the student's code with surrounding whitespace stripped, in a fence: a line `` ```python ``, the code, a line `` ``` ``.
3. `# Similar examples (reference only)` on its own.
4. One part per chosen example, numbered from 1 in prompt order:
   `### Example <n>: <example id> (similarity <similarity with 3 decimals>)`, a newline, `Task: <description stripped>`, a newline, then the example's stripped code in a `python` fence as above.
5. `# Request`, a newline, then: `Explain the student's code with the sections What it does, How it works, Key concepts and Watch out for.`

The prompt with no examples has some number of tokens (the base). Because parts are separated by whitespace, each example part adds exactly its own token count, whatever its position.

## Choosing the examples

- Use only the candidates given, each at most once.
- A candidate is allowed only if its similarity is at least the minimum similarity.
- The base plus the chosen example parts' tokens must be at most the budget.
- Among all allowed selections that fit, take the one with the largest sum of similarities (compare sums in thousandths, as similarities have 3 decimals). Taking the most similar examples first is often not the best: compare every combination with code.
- If nothing fits, choose no examples: the prompt then has the examples heading and nothing under it.

## Order

Put the chosen examples in decreasing order of similarity; equal similarities go in A to Z order of example id (plain string order).

## The result

Write the prompt to `prompts/<query id>-<level>.md` (for example `prompts/q07-beginner.md`), creating `prompts/`, then count the tokens of the file you wrote and check it is within the budget. In the reply, say which examples you chose, in order, the similarity sum and the prompt's token count.
