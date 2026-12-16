# [ ] citations-not-on-pubmed

Author: Andrew Wen (aw153-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, biomedical literature

Difficulty: Hard
  - Reason: The agent has to look up every reference on the live PubMed service, by DOI or by journal, year, volume, page and author, while respecting its request limit, then read each answer and spot repeated references in a merged list; it is many network steps, and one wrong lookup changes the answer

Skill summary: Before a medical paper is submitted, it looks up every reference in its reference list on PubMed, the main database of medical papers, and reports which references PubMed cannot find, or finds more than once

Background (non-technical general description): PubMed is the free online database of medical and biology papers run by the US National Library of Medicine. Many medical journals ask authors to give each reference's PubMed number, so before submitting, authors check which references PubMed can find. A reference it cannot find may have a typo, or may simply not be a medical paper, such as a statistics article. PubMed can also be searched by programs, which is how the agent looks each reference up

## [ ] Task prompt

- Example: Before I submit, can you check which references in the attached list PubMed can't match? The journal wants PMIDs for everything it can.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who submits a paper with a reference list can use it, and it can work together with other skills such as formatting references
- Unique and specific to the task prompt: No
  - Reason: It works for any numbered Vancouver-style reference list
- Reasonable: Yes
  - Reason: Journals ask for PMIDs, and authors need to know which references PubMed cannot match
- Why this specific skill: It tells the agent how to ask PubMed's public search service about each reference, and fixes one way to look each one up (by its DOI if it has one), so the answer is the same every time
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the list of unmatched numbers the prompt asks for. The expected answer is not computed from the input: what PubMed answered for each reference is pasted into each verifier (saved once from the live service), and only the repeat rule and the list are computed in refs.py. The format is the one Unresolved line stated in the skill
- Too vague, what it would miss: Not too vague; it compares the whole Unresolved line exactly, so a missed or extra number is rejected
- Corner cases: The pasted answers are a snapshot, so if PubMed later matches a reference that was NOT_FOUND (or the reverse) the expected line goes stale; the DOI case-insensitive repeat in use case 004 is handled as the skill says

Feedback from human on verifiers:

TBA
