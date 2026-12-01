---
name: transcribe-complete-questions-from
description: Transcribes complete Algebra II Regents exam questions from a supplied page interval into structured JSON. Use it when asked to convert extracted exam pages into question records.
---

# Transcribe complete questions from

## Job

Convert the supplied inclusive page interval of the Algebra II Regents exam into JSON question records. The extracted text of each page in the interval is given in the message; work from that text.

## Page interval and completeness

- Use the supplied start and end pages as inclusive bounds.
- The interval must be within the valid page range for the booklet and may not be longer than five pages.
- If the interval is outside the valid range or too long, do not produce a transcription.
- Work through pages in increasing order.
- Include only complete questions.
- A question is complete only if its beginning and all continuation pages are inside the interval.
- If a question starts before the interval or continues after it, omit the whole question.
- If the interval contains no complete questions, the `questions` object is empty.

## Question records

- Use the printed question number as the string key for each question record.
- Each question record has exactly three fields:
  - `prompt`: the shared setup, answer choices, and single-response instructions.
  - `subquestions`: the separately printed response prompts in printed order, or an empty list if there are none.
  - `pages`: every one-based page in the interval containing the question, including continuation pages, in increasing order without duplicates.
- Keep answer choices in `prompt`; choices are not subquestions.
- Join continuation text within the interval into the correct question record. Lines that only say a question is continued (on the next page, or from the previous one) are not part of the question.
- A response prompt is a separately printed paragraph that asks the student for one response (to state, write, determine, use or interpret something), together with its own lead-in and follow-up sentences such as "Justify your answer" or "Explain". Each one is one subquestion; the text before the first of them is the `prompt`.

## Transcription rules

- Copy extracted math, diagram, and table text as supplied, even when it is garbled, incomplete, or out of order.
- Make only easy, unambiguous formatting or notation fixes when the intended text is clear from the extraction.
- Otherwise preserve the supplied text.
- Do not infer missing content, solve the questions, or reconstruct missing visuals.
- Skip booklet instructions, headers, footers, blank work space, and reference sheets.
- Make one best-effort pass. Do not reread pages or dwell on ambiguous math. Check grouping, required fields, and source pages once, then save.

## Saved files

- Create the transcription file at `transcriptions/questions.json` relative to your working directory, creating the `transcriptions` directory if needed.
- Save it as UTF-8 JSON.
- The saved JSON has exactly the top-level keys `start_page`, `end_page`, and `questions`.
- `start_page` and `end_page` are whole numbers.
- `questions` is an object whose keys are the printed question numbers as strings.
- Each value in `questions` is an object with exactly the keys `prompt`, `subquestions`, and `pages`.
- `answer.json` gives the saved path and the same transcription object.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "transcription": {
    "start_page": <a whole number: integer>,
    "end_page": <a whole number: integer>,
    "questions": {
      "<key>": {
        "prompt": "<question text, shared setup and any multiple-choice options>",
        "subquestions": [
          "<string>"
        ],
        "pages": [
          <a whole number: integer>
        ]
      }
    }
  }
}
```

Its fields:

- `path` (text): Saved JSON path relative to your working directory
- `transcription` (object): Complete transcription, identical to the saved JSON
  - `start_page` (whole number)
  - `end_page` (whole number)
  - `questions` (object): Printed question numbers mapped to their question records
    - each key maps to a object
