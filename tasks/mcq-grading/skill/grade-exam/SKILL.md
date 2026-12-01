---
name: grade-exam
description: Grades all 20 MCQs for one student from an answer key, with typo-tolerant matching. Use it when asked to grade a student's multiple-choice exam.
---

# Grade exam

## Task

Grade all 20 multiple-choice questions for exactly one student. Exclude all short-answer questions.

## Given data

The case includes:

- The student's exact roster name.
- The student's response to each of the 20 MCQs, normalized to uppercase with surrounding whitespace removed. An empty response means the question was left blank.
- The authoritative answer key, giving the correct option letter for each MCQ.
- The question paper listing the letter and text of each option, used when a response is written out rather than given as a letter.

## Grading rules

- Grade only questions 1 through 20. Exclude all short-answer questions.
- Award 1 point for the correct option letter, or for written-out text that identifies the correct option. Award 0 otherwise.
- Compare written-out text against the listed options:
  - Ignore case and spacing.
  - First check for an exact match to one of the listed option texts.
  - If there is no exact match, accept a small typo of one missing, extra, substituted, or transposed character, but only when the intended option is unambiguous and its meaning is preserved.
- Award 0 points for incorrect option letters, off-option text, ambiguous matches, invalid letters, and blanks.

## Report construction

- Use the student's exact roster name as the only student name.
- Build one mark per question, sorted by question number from 1 to 20. Each mark contains the question number, the student's response exactly as provided, the keyed correct answer letter, and the points awarded.
- Set the score to the sum of the points across all 20 questions.
- Set the possible to 20.
- Set `total_score` to the same score and `total_possible` to 20.

## Output file

- Write the report object as JSON to `reports/grades.json` in your working directory.
- The JSON file must contain exactly the same data as the `report` field of `answer.json`.
- Shape of that JSON file:
  - Top-level keys: `students`, `total_score`, `total_possible`.
  - `students` is a list containing exactly one object with keys `name`, `marks`, `score`, `possible`.
  - `marks` is a list of 20 objects, each with keys `question_number`, `response`, `correct_answer`, `points`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "report": {
    "students": [
      {
        "name": "<string>",
        "marks": [
          {
            "question_number": <a whole number: integer>,
            "response": "<string>",
            "correct_answer": "<string>",
            "points": <a whole number: 1 for the correct letter or identifiable correct option text, otherwise 0>
          }
        ],
        "score": <a whole number: integer>,
        "possible": <a whole number: integer>
      }
    ],
    "total_score": <a whole number: integer>,
    "total_possible": <a whole number: integer>
  }
}
```

Its fields:

- `path` (text): the path of the report file you wrote, exactly `reports/grades.json`
- `report` (object)
  - `students` (list)
    - `name` (text)
    - `marks` (list)
      - `question_number` (whole number)
      - `response` (text)
      - `correct_answer` (text)
      - `points` (whole number): 1 for the correct letter or identifiable correct option text, otherwise 0
    - `score` (whole number)
    - `possible` (whole number)
  - `total_score` (whole number)
  - `total_possible` (whole number)
