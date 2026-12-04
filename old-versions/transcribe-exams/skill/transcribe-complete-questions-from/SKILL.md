---
name: transcribe-complete-questions-from
description: Transcribe the complete exam questions found in a page range of an exam's extracted text into a JSON file of prompts, subquestions and source pages.
---

# Transcribe complete questions from an exam page range

You get the extracted text of an exam booklet, page by page, and an inclusive page range (start page to end page, at most five pages; refuse a longer range or pages outside the booklet). Transcribe the questions in that range.

## Rules

- Read only the pages in the range, in increasing order.
- Key each question by its printed question number, as a string (`"7"`, `"34"`).
- Include only complete questions: a question counts only if every page it appears on (its start and any continuation, e.g. "Question 36 is continued on the next page") lies inside the range. A question that starts before the range or continues after it is left out entirely. If no question is complete, the result is an empty object.
- `prompt`: the question's text, including shared setup, a table or diagram's text, answer choices, and a single response instruction. Choices are never subquestions.
- `subquestions`: only the separately printed response prompts (e.g. "State the period…", "State the amplitude…"), in printed order, as strings. A question with one response and multiple-choice questions have an empty list. Join a continuation into the same question.
- `pages`: every one-based page the question appears on, in increasing order, continuations included.
- Skip booklet instructions, part headers, page headers and footers, "Use this space for computations", blank pages, work space and reference sheets.
- Copy the extracted text as given, even when math symbols are garbled. Fix only obvious formatting; never solve, invent missing text or redraw visuals. One careful pass is enough.

## Result

Write `questions.json`: one JSON object keyed by question number, each value an object with exactly `prompt` (string), `subquestions` (list of strings) and `pages` (list of integers):

```json
{
  "12": {"prompt": "...", "subquestions": [], "pages": [6]},
  "36": {"prompt": "...", "subquestions": ["...", "..."], "pages": [22, 23]}
}
```

With no complete question in the range, write `{}`.
