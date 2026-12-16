# [ ] pubmed-coauthor-paper-count

**Decision: Mergeable into citations-not-on-pubmed, which is kept. Same job (look papers up on PubMed and report a fact from their records); counting a paper's authors on its own is too simple to be a useful task, but as one question in a PubMed lookup skill it adds finding a paper from a loose citation and leaving group names out of the author count. The author gets credit**

Author: Andrew Wen (aw153-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, bibliographic records

Difficulty: Easy
  - Reason: One lookup and a count; the traps are finding the right paper from a loose citation rather than a correction or comment on it, counting PubMed's list rather than the journal's page, and leaving out group names (the RECOVERY paper lists 27 entries, 26 of them people)

Skill summary: A researcher or student asks how many authors a paper has, as PubMed lists them (for journal club slides, a citation database or a bet with their PI); it finds the paper on PubMed from its ID, DOI or a loose citation, reads PubMed's own author list and counts the people on it, leaving out group names such as "RECOVERY Collaborative Group"; for example, the 2001 human genome paper by Lander and colleagues lists 256 people

Background (non-technical general description): PubMed is the free database of biomedical literature run by the US National Library of Medicine, and NCBI provides programmatic access to it through its E-utilities. Researchers, librarians and students often need facts about a paper, such as how many authors it lists, and the paper's PubMed record can differ from a journal's own page

## [ ] Task prompt

- Example: For our journal club slides: how many authors does PubMed list on the Fire et al. RNAi paper, doi 10.1038/35888?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who works with PubMed records or citation data can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any paper on PubMed
- Reasonable: Yes
  - Reason: Researchers really need the author count PubMed lists, for example for a citation database
- Why this specific skill: It fixes what counts as an author: Author rows only, with collective names left out and repeated names counted twice
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one number the prompt asks for, the expected value is counted by byline.py from a byline pasted into each verifier from PubMed's ESummary (not fetched live), and the Authors line is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the Authors line exactly, so a count that includes the consortium or drops a repeated name fails
- Corner cases: Case 002 (the 2012 ENCODE paper) expects "Authors: 0", because PubMed lists only "ENCODE Project Consortium"; a person would rather be told that PubMed names only the consortium, so the answer 0 reads oddly. Case 002 has only a consortium, so the right answer is Authors: 0, and case 005 has two repeated names that count twice. Because the byline is pasted, a later correction to the PubMed record would make the expected number stale; there is no tolerance, so an off-by-one fails

Feedback from human on verifiers:

TBA
