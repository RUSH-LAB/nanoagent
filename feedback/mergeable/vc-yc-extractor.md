# [ ] vc-yc-extractor

**Decision: Mergeable into vc-report-generator, which is being revised. Tracking YC startups is a real investor need, but this version reads a saved copy of YC's public directory page; in the merged task pulling the companies of an industry and batch years is one step of the screening memo, with the agent using YC's directory itself. The author gets credit**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, startup directory

Difficulty: TBA
  - Reason: TBA

Skill summary: It reads a saved Y Combinator directory web page and lists the companies that match a chosen industry, batch season and range of batch years

Background (non-technical general description): Y Combinator (YC) is a well-known US startup accelerator that publishes a public Startup Directory listing its companies by batch, industry and location. Investors and researchers sometimes save that web page and want a filtered list, for example the companies from certain years in one industry. The task works from the saved page rather than the live site

## [ ] Task prompt

- Example: I saved the YC company directory page in my browser, it's attached. Which of the companies on it are fintech companies?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the layout of the saved YC directory page, where the batch, industry and sub-industry tags come in a set order
    - Why bundle: Anyone who saves a directory page can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any industry, season and year range on the saved page
- Reasonable: Yes
  - Reason: A person working from a saved page needs the matching companies without reading hundreds of cards
- Why this specific skill: It says which tag is the industry and how seasons and year ranges match, which the page does not say
- Could other common skills do it: No
  - Reason: Without the skill the agent has to guess which tag is the industry and whether a sub-industry counts, and the page is a large HTML file with no stated structure

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the exact list of matching names. The expected names are parsed from the saved HTML by directory.py (the student's reader) and filtered by keeps() in extract.py, and the format matches the skill's Output format
- Too vague, what it would miss: Not too vague; the list of names must be exactly the matching set, so a missed company or an added sub-industry match is rejected
- Corner cases: Names and order are compared ignoring case and order (extract.py:check), so a wrongly cased name is accepted; HTML entities are unescaped in the expected names; none found otherwise

Feedback from human on verifiers:

TBA
