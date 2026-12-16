# [ ] transcribe-exams

**Decision: Revise. A real need (a teacher turning a past state exam into a question bank or review packet), but three changes: no teacher wants a questions.json file, they want the finished end-to-end booklet or review packet (the chosen questions laid out ready to print or share); the Regents exams are published on the state education department's site, so the agent should fetch the exam itself rather than have it attached; and the checker only looks for a short phrase from each question, so a question cut short or missing its answer choices would pass**

Author: fancasey
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, exam transcription

Difficulty: TBA
  - Reason: TBA

Skill summary: It transcribes the complete questions on a chosen range of pages of an exam booklet into a structured list of prompts, subquestions and the pages they came from

Background (non-technical general description): Instructors, teaching staff and students often need the questions from a past exam turned into text, for example to build a question bank or practice set. Exams are usually distributed as PDF booklets, with questions that may have several parts and run across pages

## [ ] Task prompt

- Example: I've attached the August 2026 Algebra II Regents. Could you transcribe the complete questions on pages 20 through 24 into questions.json? I need each question's text, its separate parts and which pages it's on, for our question bank.
- Natural or too structured: Too structured
  - Reason: Every prompt asks for a questions.json file with set keys, which is a developer's format; a teacher asks for the review packet or booklet itself

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the question bank's own questions.json layout and its own rules for what a complete question and a subquestion are
    - Why bundle: Anyone who turns exam PDFs into question banks can use it, and it can work together with PDF skills
- Unique and specific to the task prompt: No
  - Reason: It works for any page range of any exam booklet
- Reasonable: Yes
  - Reason: Teachers and tutors do build question banks and flashcards from past exams
- Why this specific skill: The rules for complete questions, subquestions and pages are the project's own
- Could other common skills do it: No
  - Reason: A common PDF skill would read the text but not know which questions count as complete, what a subquestion is or the JSON layout

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the right questions, their pages and the number of subquestions, and the JSON keys are in the skill. But the expected answer is pasted, not computed from the PDF (QUESTION_PAGES, PROMPT_ANCHORS and SUBQUESTION_ANCHORS in exam.py), and the transcribed text is only checked for a short fragment
- Too vague, what it would miss: It would accept a prompt that holds the anchor phrase but is cut short or wrong elsewhere, such as missing answer choices or a wrong figure text, because only a fragment like "The value of" must appear (exam.py:105). Subquestions are also checked only by one fragment each
- Corner cases: A right transcription is rejected if it splits question 36 into a different number of subquestions than 4, or if a line break hyphenates an anchor phrase (exam.py:108, 112). A prompt that only contains a fragment such as "is equivalent to" can pass for the wrong question text

Feedback from human on verifiers:

TBA
