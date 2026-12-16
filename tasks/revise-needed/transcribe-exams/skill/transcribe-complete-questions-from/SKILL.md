---
name: transcribe-complete-questions-from
description: Transcribe the complete exam questions on a range of pages of an exam PDF into a JSON file of prompts, subquestions and source pages.
---

# Transcribe complete questions from an exam's pages

You get an exam booklet as a PDF and a range of pages, first to last, both included. Transcribe the questions on those pages.

## Reading the PDF

Pages are numbered from 1, the PDF's first page, whatever page numbers are printed on them. Get each page's text with pypdf, which is installed:

```python
from pypdf import PdfReader
pages = [page.extract_text() for page in PdfReader("exam.pdf").pages]  # pages[0] is page 1
```

Read only the pages in the range, in order.

## Rules

- Key each question by its printed question number, as a string (`"7"`, `"34"`).
- Include only complete questions: every page a question appears on, from its start to any continuation ("Question 36 is continued on the next page"), must lie in the range. A question that starts before the range or continues after it is left out entirely, even the part that is inside. If no question is complete, `questions` is empty.
- `prompt`: the question's text, with any shared setup, the text of a table or diagram, the answer choices and a single response instruction. Answer choices are never subquestions.
- `subquestions`: only the separately printed parts that each ask for an answer of their own ("State the period…", "State the amplitude…"), in printed order. A sentence that only says how to give the one answer ("Express the result in the form…", "Justify your answer.", "Round to the nearest hundredth.") is not a part: it stays in the prompt, or in the part it belongs to. A question with one response, and every multiple-choice question, has an empty list. A continuation joins the same question.
- `pages`: every page the question appears on, in increasing order, continuations included.
- Skip booklet instructions, part headers, page headers and footers, "Use this space for computations", blank pages, work space, scrap paper and reference sheets.
- Copy the extracted text as it comes, even when math symbols are garbled. Fix only obvious formatting; never solve a question, invent missing text or redraw a figure.

## Output format

Write `questions.json` in the working folder: one JSON object with exactly `start_page` and `end_page` (the range, as whole numbers) and `questions`, an object keyed by question number whose values each have exactly `prompt` (text), `subquestions` (a list of texts) and `pages` (a list of whole numbers):

```json
{
  "start_page": 4,
  "end_page": 8,
  "questions": {
    "9": {"prompt": "...", "subquestions": [], "pages": [4]},
    "10": {"prompt": "...", "subquestions": ["...", "..."], "pages": [6, 7]}
  }
}
```

With no complete question in the range, `questions` is `{}`. In the reply, say briefly which questions you included.
