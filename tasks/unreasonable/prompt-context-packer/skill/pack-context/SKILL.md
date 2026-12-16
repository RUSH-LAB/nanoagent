---
name: pack-context
description: Pick which retrieved worked examples go into a code-explanation prompt to get the most similarity within a token budget, and write the prompt file.
---

# Packing examples into a code-explanation prompt

Our tutoring pipeline explains a student's code with a prompt that also shows similar worked examples from the
course bank. The person gives you a query id (such as `q07`), the student's level (beginner, intermediate or
advanced), the token budget for the whole prompt, the minimum similarity, and `retrieved.json`: the student's code
(`student_code`) and the retrieved candidates (`candidates`, each with `example_id`, `description`, `similarity` and
`code`).

## Counting tokens

A token is a run of word characters or a single other non-space character: count the matches of the regex
`\w+|[^\w\s]`. Count with code, never by eye.

## The prompt

The prompt is these parts joined by one blank line (`\n\n`), and the file ends with a single newline:

1. `# System`, a newline, the level's system text, a newline, then: `Similar examples from the course bank follow
   the student's code. Use them only for patterns and terminology; they are not the student's code.`
   - beginner: `You are a patient teaching assistant. The student is a beginner: use plain words, define every
     technical term, and walk through one small example input.`
   - intermediate: `You are a teaching assistant. The student is intermediate: explain the control flow, name the
     data structures used, and give the time complexity informally.`
   - advanced: `You are a teaching assistant. The student is advanced: be concise, give the algorithm, its time and
     space complexity in Big-O, and its edge cases.`
2. `# Student's code`, a newline, then the student's code with surrounding whitespace stripped, in a fence: a line
   `` ```python ``, the code, a line `` ``` ``.
3. `# Similar examples (reference only)` on its own.
4. One part per chosen example, numbered from 1 in prompt order: `### Example <n>: <example id> (similarity
   <similarity with 3 decimals>)`, a newline, `Task: <description stripped>`, a newline, then the example's stripped
   code in a `python` fence as above.
5. `# Request`, a newline, then: `Explain the student's code with the sections What it does, How it works, Key
   concepts and Watch out for.`

Each text in backticks above is one line in the prompt. Because the parts are separated by whitespace, each example
part adds exactly its own tokens to the prompt, wherever it sits.

## Choosing the examples

- Only the candidates given, each at most once, and only those whose similarity is at least the minimum (a
  candidate exactly at the minimum is allowed).
- The whole prompt, with the chosen examples, must be at most the budget.
- Among all selections that fit, take the one with the largest sum of similarities. Taking the most similar
  examples first is often not the best: compare every combination with code.
- If nothing fits, choose no examples: the prompt then has the examples heading and nothing under it.
- Put the chosen examples in decreasing order of similarity; equal similarities go in A to Z order of example id.

## Output format

Write the prompt to `prompts/<query id>-<level>.md` in your working directory (for example
`prompts/q07-beginner.md`), creating `prompts/`. Then count the tokens of the file you wrote, explain briefly what
you chose, and end your reply with `<answer>` on a line of its own, then `Examples: ` and the chosen example ids in
prompt order separated by a comma and a space (or `none`), then `Tokens: ` and the file's token count, then
`</answer>` on a line of its own:

```
<answer>
Examples: mbpp-12, mbpp-3
Tokens: 377
</answer>
```
