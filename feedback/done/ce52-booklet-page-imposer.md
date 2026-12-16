# [ ] ce52-booklet-page-imposer

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, print layout

Difficulty: Easy
  - Reason: The job is a fixed page ordering rule that a short script or a careful hand count does, with the only extra step being counting the pages of an attached PDF; the traps are padding blanks at the end and keeping the original page numbers for partial or blank-cover booklets

Skill summary: For a booklet made of sheets printed on both sides, stacked one inside another and folded in half (like a comic book), it works out which two pages to print on the front and back of each sheet, for example pages 8 and 1 on the front of the outer sheet and 2 and 7 on its back for an 8-page booklet, so the pages read in order once folded

Background (non-technical general description): To make a small booklet at home, you print two pages side by side on each side of a sheet, stack the sheets, fold them in half and staple along the fold. The pages can't simply be printed in order: on an 8-page booklet, the first sheet holds pages 8 and 1 on the front and 2 and 7 on the back. If the page count is not a multiple of four, blank pages are added at the end. Many home and office printers have no booklet setting, so people have to work out this order themselves

## [ ] Task prompt

- Example: I've finished my zine, it's 10 pages, and I want to print it at home as a little folded booklet: print double sided, fold the stack in half and staple it. Which pages go on which side of each sheet?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who prints a folded and stapled booklet can use it, and it can work together with other skills such as ones that make the PDF
- Unique and specific to the task prompt: No
  - Reason: It works for any booklet of any number of pages, not just this prompt
- Reasonable: Yes
  - Reason: Printers without a booklet mode need the page order worked out by hand
- Why this specific skill: It fixes which page goes on which half of each side of each sheet, and that blanks always go at the end
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the sheet layout the prompt asks for. The expected lines are computed by a solver in verifiers/booklet.py (padded_pages and expected_sheets, booklet.py:15-44) from the page list, and the page count of the PDF is read with pypdf for use case 002. The Sheet N front and back lines it enforces are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line of every sheet exactly, so one swapped page or misplaced blank is rejected
- Corner cases: In use case 004 the blank goes right after page 1 (verifier_004.py), which matches "inside of the front cover left blank", though someone could read it differently. Extra spaces are ignored, but "Blank" with a capital B is rejected. Otherwise none found

Feedback from human on verifiers:

TBA
