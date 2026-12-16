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
