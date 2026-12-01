---
name: pack-context
description: Selects the best matching worked examples for an explanation prompt within a token budget, by similarity, and renders it. Use it when retrieving examples for code explanations.
---

# Pack context

## Task

You are given one case: a student's code, a query identifier, a student level, a list of candidate examples, and limits. Each candidate has an id, a task description, its code, a similarity value, and a token count. You are also told the prompt's token count with no examples, the maximum token budget for the whole prompt, and the minimum similarity a candidate must have to be included.

Choose which candidates to put into an explanation prompt so that the sum of their similarities is as large as possible, while staying within the token budget. Then write the rendered prompt file and a JSON result.

## Selection rules

- Every chosen candidate must be distinct.
- A candidate may be chosen only if its similarity, rounded to 3 decimal places, is at least the minimum similarity.
- The chosen examples together may use at most the difference between the maximum token budget and the no-example token count.
- Round each similarity to 3 decimal places. Compare sums of these rounded similarities, and report the resulting sum rounded to 3 decimal places.
- Trying the most similar examples first is not guaranteed to give the best sum; you must compare combinations. Use a shell or Python to enumerate, backtrack, or search the combinations if helpful.
- Use only the candidates supplied in the message; do not invent or fetch others.
- If no candidate can be chosen, choose none. The empty selection is valid. Every case has a valid answer; do not refuse.

## Ordering

Put the chosen examples in decreasing order of similarity. If two examples have the same rounded similarity, put the one with the smaller id first, using normal string order.

This same order is used for the example blocks in the prompt and for the ordered list of example ids in the JSON result.

## Token counting

Count tokens with the regex `\w+|[^\w\s]`.

The token count of the written prompt file is exactly the no-example token count plus the sum of the token counts of the chosen examples. After writing the file, count the file you actually wrote and use that count in the JSON result.

## Prompt file

The prompt file's path is `prompts/<query identifier>-<student level>.md`. Write the file there, creating the `prompts` directory if needed.

The file has this exact structure, with sections separated by a single blank line and a trailing newline at the end:

- `# System`  
  The system text for the given student level, on its own line, exactly:
  - beginner: "You are a patient teaching assistant. The student is a beginner: use plain words, define every technical term, and walk through one small example input."
  - intermediate: "You are a teaching assistant. The student is intermediate: explain the control flow, name the data structures used, and give the time complexity informally."
  - advanced: "You are a teaching assistant. The student is advanced: be concise, give the algorithm, its time and space complexity in Big-O, and its edge cases."

  followed on the next line by this sentence:  
  "Similar examples from the course bank follow the student's code. Use them only for patterns and terminology; they are not the student's code."

- `# Student's code`  
  The student's code, stripped, inside a Python code fence.

- `# Similar examples (reference only)`  
  For each chosen example in prompt order, starting at 1, add a block:
  - `### Example <number>: <example id> (similarity <similarity rounded to 3 decimals>)`
  - `Task: <task description>`
  - The example's code, stripped, inside a Python code fence.

  If no examples were chosen, write the heading with no example blocks below it.

  Each section and each example block is separated from the next by a single blank line; within a section or block, lines follow one another with no blank line (the heading line, then its text, then the code fence).

- `# Request`  
  This sentence:  
  "Explain the student's code with the sections What it does, How it works, Key concepts and Watch out for."

## JSON result

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder. It is a flat JSON object with exactly six members:

- the query identifier, as text;
- the student's level, as text;
- the chosen example ids, as a list of text, in prompt order;
- the prompt file path, as text;
- the total token count of the written prompt file, as a whole number;
- the similarity sum, as a number rounded to 3 decimal places.

Do not write the answer as a chat message. Finish by writing this JSON file; a run that ends without it has failed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "query_id": "<string>",
  "skill_level": "<the student's level, as given>",
  "example_ids": [
    "<string>"
  ],
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "total_tokens": <a whole number: integer>,
  "similarity_sum": <a number: the chosen examples' similarities summed, 3 decimals>
}
```

Its fields:

- `query_id` (text)
- `skill_level` (text): The student's level, as given
- `example_ids` (list): The chosen examples in prompt order
- `path` (text)
- `total_tokens` (whole number)
- `similarity_sum` (number): The chosen examples' similarities summed, 3 decimals
