# [ ] tonylexfi-evidence-audit

**Decision: Mergeable into pc-evidence-audit, which is kept in [technical/pc-evidence-audit.md](../technical/pc-evidence-audit.md). Same job (check that each quoted piece of evidence really appears on the page it cites), here a draft article's footnotes checked against saved copies of the linked pages; as written the pages come as a developer tool's capture log (status codes, redirect links) and the check is exact string matching. The author gets credit**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, newsroom fact-checking

Difficulty: TBA
  - Reason: TBA

Skill summary: It checks each footnote in a draft article against the archived copies of the pages it cites, and reports which footnotes hold up and what is wrong with the others

Background (non-technical general description): News articles back up their claims with footnotes that cite web pages, and fact-checkers and editors need to confirm that each cited page really says what the article claims. Newsrooms use web archiving tools to keep a saved copy of each cited page, since live pages can change or disappear. This job checks the draft's quotes against those saved copies

## [ ] Task prompt

- Example: I'm fact-checking our budget story before it runs tonight. The draft is attached, and so is the archiver's capture log for every link in its footnotes. Which footnotes actually check out against what we captured, and what's wrong with the others?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the newsroom archiver's capture log format and a footnote layout of link, dash and quoted passage
    - Why bundle: Any editor or fact-checker can use it, and it can work together with other editing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any draft and capture log in this format
- Reasonable: Yes
  - Reason: Editors do check that quotes match what was captured before publishing
- Why this specific skill: The verdict depends on the first-applies order of six checks and on exact comparison with nothing normalized
- Could other common skills do it: No
  - Reason: The run has no internet access and the verdict names and the capture log meaning exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each footnote's verdict as the prompt asks. The expected verdicts are computed by rules.expected from the parsed draft and capture log of the case, with exact string comparison. The verdict words are stated in the skill, but the check is looser than the skill
- Too vague, what it would miss: It is too loose in two ways: it sorts the lines before comparing (evidence.py:56), so footnotes listed in the wrong order are accepted, and it ignores case, so http error would pass. Each verdict itself is exact
- Corner cases: The draft and the log are read with splitlines, which also splits at U+2028 or U+0085 inside a quote or page text, and footnote lines that do not match the exact link, dash, quote pattern are silently dropped. None of the five cases has either

Feedback from human on verifiers:

TBA
