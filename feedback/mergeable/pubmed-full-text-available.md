# [ ] pubmed-full-text-available

**Decision: Mergeable into citations-not-on-pubmed, which is kept. Same job (look papers up on PubMed and report a fact from their records), here which papers on a reading list PubMed marks as free full text; it adds finding papers named from memory and PubMed's free full text filter to the merged PubMed lookup skill. The author gets credit**

Author: Andrew Wen (aw153-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, biomedical literature

Difficulty: TBA
  - Reason: TBA

Skill summary: It checks which papers on a reading list, given by ID, DOI or description, PubMed marks as having free full text

Background (non-technical general description): PubMed is the free database of biomedical literature run by the US National Library of Medicine, and NCBI provides programmatic access to it through its E-utilities. Papers are identified by a PubMed ID or a DOI, and PubMed marks which ones have free full text. Students, researchers and librarians building reading lists want to know which papers they can read without a subscription

## [ ] Task prompt

- Example: I'm putting together background reading on the early COVID-19 outbreak for a seminar. Which of these does PubMed have free full text for? PMID 31995857, DOI 10.1056/NEJMoa2001017, DOI 10.1136/bmj.m806, DOI 10.1016/S0140-6736(20)30183-5 and PMID 32108495.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a reading list of papers can use it, and it can work together with other literature skills
- Unique and specific to the task prompt: No
  - Reason: It works for any list of PMIDs, DOIs or remembered papers, not just these prompts
- Reasonable: Yes
  - Reason: People often need to know which papers on a reading list their students can open for free
- Why this specific skill: PubMed's own search fields and its free full text filter have to be queried in a set way to get the same subset
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks what the prompt asks for, and the format rules (PMID or DOI lines, None, list order, repeats counted once) are all in the skill. The expected answer is computed by a solver (selection.py) from PubMed answers saved on 2026-12-06 (pubmed.py), not from the live service the agent queries, and the five lists are pasted into the verifiers
- Too vague, what it would miss: Not too vague; it compares the whole list of lines exactly, in order
- Corner cases: The skill says to write a DOI as the list writes it, but the expected line is the bare DOI, so an answer that keeps the https://doi.org/ or doi: form from use case 5 is rejected. PubMed's free full text status can also change after the saved snapshot, which would make a right live answer fail

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #111 (aw153-rice, aw153): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: verifiers/pubmed.py gains SEARCHES for the new lookups; use-cases/006-010.json and verifiers/verifier_006-010.py added (live PubMed, as in 001-005). 006 PMIDs 99999999, 1234567 and 31995857; 007 Watson-Crick, Fire RNAi and Laemmli; 008 two Nature ML papers; 009 one DOI given twice in different case; 010 two GeneReviews chapters and PMID 1234567
- Review points it touches: Task prompt: 006's ids are placeholders and its 'One of those numbers may be a typo' exists for the case; 010 reuses PMID 1234567; 009 repeats a DOI in other case. Verifier: SEARCHES extended
- Your update:
