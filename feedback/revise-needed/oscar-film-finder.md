# [ ] oscar-film-finder

**Decision: Revise. The question is realistic and the rules are right, but the skill's only source is a CSV in one person's GitHub project (DLu/oscar_data, pinned to a commit), and nothing tells the agent or the reader it is trustworthy. Point the skill at the Academy's own records, its Awards Database (awardsdatabase.oscars.org) and the ceremony pages on oscars.org, and rebuild the checker's saved answers from them, checking each case's answer against the official records**

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, film awards

Difficulty: Medium
  - Reason: The agent has to download and read the full nominations table and apply every condition to every film, minding that a ceremony counts as the year of its films, that the old black-and-white and color awards count as one award, and that a nomination naming several films counts for each; memory alone usually misses or adds a film

Skill summary: A film fan asks an Oscars question such as "which films from 2000 through 2024 won Best Picture but not Best Director?"; it looks the answer up in a public copy of the Academy's full list of nominations and winners rather than answering from memory, counting each ceremony as the year of the films it honored (the March 2024 ceremony counts as 2023); for that question the answer is nine films, from Gladiator (2000) to CODA (2021)

Background (non-technical general description): The Academy Awards, or Oscars, are the annual US film awards given by the Academy of Motion Picture Arts and Sciences, with nominees and winners in categories such as Best Picture. Film fans, writers and researchers often ask which films won some awards but lost or missed others, over a span of years. Answering needs the Academy's official records, not memory

## [ ] Task prompt

- Example: Which films from 2000 through 2024 won Best Picture but didn't win Best Director? Settling an argument with my brother.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone curious about the Oscars can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any years and any award conditions
- Reasonable: No
  - Reason: People do ask these questions, but the skill sends the agent to an unofficial copy of the records on GitHub instead of the Academy's own database
- Why this specific skill: The film year convention, the merged black and white and color awards and the pinned records are defined only in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the films the prompt asks for. The expected list is computed by expected() in verifiers/checks.py from verifiers/data.py, nominations saved once from the pinned commit's oscars.csv, with the years and awards typed in from the prompt. The Title (year) lines and none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the whole set of films and years, so a missing or extra film fails
- Corner cases: Case 005 says Casting got its own Oscar "this year", which is true for a run in 2026 (the March 2026 ceremony) but no longer once the next ceremony is held in March 2027. Titles are compared ignoring case, accents, curly quotes and extra spaces, so a title written differently from the records still passes; a repeated line is rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #111 (aw153-rice, zf28): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: verifiers/data.py regenerated with every film year (all 37 years on the branch unchanged; the ~1300 deleted lines are rewrapping); use-cases/006-010.json and verifiers/verifier_006-010.py added. 006 foreign language film winners 1947-1960 (honorary awards); 007 Best Actress at the April 1969 ceremony; 008 best-song winners from Best Picture nominees that lost, 1970-2020; 009 1980s films nominated for Picture, Director and Actor that won none; 010 films that won both Best Actor and Best Actress
- Review points it touches: Verifier: the data file covers more years. Corner cases: honorary awards (006), a ceremony date rather than a film year (007). Task prompt: five more prompts
- Your update:
