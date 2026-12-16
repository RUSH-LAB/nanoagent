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

## Updates from student PRs

### PR #111 (aw153-rice, aw153): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: use-cases/006-010.json and verifiers/verifier_006-010.py added (live PubMed, author lists held as verifier facts); skill, solver and cases 001-005 unchanged. 006 Bradford 1976; 007 Sanger's Croonian Lecture; 008 Watson and Crick 1953; 009 a WormBook chapter; 010 the BNT162b2 trial by DOI
- Review points it touches: Verifier, Corner cases: 010 is 004's paper (PMID 33301246, 'Authors: 29') by DOI instead of name; 006-008 are one- and two-author classics answerable from memory. Task prompt: five more prompts
- Your update:
