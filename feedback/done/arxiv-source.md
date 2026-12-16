# [ ] arxiv-source

Author: Zeyu Yang (zeyuyang8)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, academic papers

Difficulty: Medium
  - Reason: The work is finding the right paper (sometimes only from its title), downloading the source, unpacking it into the right folder and leaving nothing else there; the odd cases are old-style ids and single-file sources

Skill summary: It finds a paper on arXiv from however someone describes it and downloads and unpacks its LaTeX source

Background (non-technical general description): arXiv is the free public website where researchers post preprints, and for most papers it also provides the LaTeX source, the files the authors typeset the paper from, including figures and bibliography. Students and researchers download it to reuse or study how a figure or table was made. Papers are identified by an arXiv id such as a year-month and number

## [ ] Task prompt

- Example: Can you grab the LaTeX source for the ResNet paper, arXiv 1512.03385, and put it in papers? I want to look at how they made the residual block figure.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the skill's own saving layout: folder named by id, old-style ids with an underscore, a single gzipped file saved as main.tex
    - Why bundle: Anyone who wants a paper's LaTeX can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any arXiv paper
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The folder layout and the unpacking rules are fixed by the skill
- Could other common skills do it: No
  - Reason: Other skills could download from arXiv but would not know the folder layout or how to unpack single-file sources

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the arXiv id in the answer and every file saved. The expected id, folder and sha256 of every file are pasted from what arXiv gave when the task was built (source.py:16-69), and the check compares the exact set of files and their bytes. The answer format and the folder name follow the Output format
- Too vague, what it would miss: Not too vague; it compares the id line, the exact file list and every file's hash
- Corner cases: Case 004 says only a reading folder, and the verifier requires reading/1406.2661 exactly, so a folder named reading-folder is rejected. The hashes are fixed, so a newer version of a paper on arXiv would reject a right download

Feedback from human on verifiers:

TBA
