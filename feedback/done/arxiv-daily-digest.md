# [ ] arxiv-daily-digest

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, academic papers

Difficulty: Hard
  - Reason: The agent must run many paged arXiv searches with waits, filter hundreds of same-surname authors by strict name, date and category rules, then fetch each paper's first-version page and save its PDF, so there are many steps and many ways to get one line wrong

Skill summary: It builds a digest of the new arXiv papers by the researchers someone names for a given date and saves each paper's original PDF

Background (non-technical general description): arXiv is the free public website where researchers post preprints of papers in physics, mathematics, computer science and related fields, organized into subject categories. Researchers often follow particular authors to keep up with new work, and a daily digest lists what those authors posted on a given day. Each paper has several versions, and the first one is the original submission

## [ ] Task prompt

- Example: Can you put together my arXiv digest for March 19, 2024? I follow Sergey Levine, Chelsea Finn, Noah A. Smith, Percy Liang and Weiyao Wang for their computer science papers, Wei Wang only for computer vision, Jun Zhu for statistical machine learning and Faming Liang for machine learning. Please save the papers too.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this person's own list of researchers and fields, its own name matching, and its own docs/raw folder layout
    - Why bundle: Anyone who follows researchers on arXiv can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any date and any list of researchers
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The name matching, the first-version date in UTC, the field table and the folder naming are the skill's own rules
- Could other common skills do it: No
  - Reason: Other skills could call the arXiv API but would not know which papers count, how to match names or how to name the folders

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the answer lines and the saved PDFs. The expected papers are computed by the skill's rules from API records saved when the task was built (digest.py:139-145), and the first-version titles and authors come from first_versions.json pasted from the abs pages. Answer lines, folder names and the exact set of folders follow the Output format. It depends on the live API still agreeing with the saved records
- Too vague, what it would miss: A PDF passes if it contains the stamp (arXiv:<id>v1 followed by a space) in a stream (digest.py:166-180), and the verifier's own hand-made one-line PDF has it, so a fake PDF would be accepted. The answer lines and folder names are compared exactly
- Corner cases: Whitespace runs in the answer lines are collapsed (digest.py:163), so a title with different spacing is accepted. Titles and authors are case sensitive and must match the v1 page exactly, so any difference from the page (accents, LaTeX) is rejected

Feedback from human on verifiers:

TBA
