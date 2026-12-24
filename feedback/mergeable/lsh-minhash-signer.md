# [ ] lsh-minhash-signer

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../../appendix/stale/feedback/technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: computing a document's short fingerprint (MinHash) with the team's hashing steps; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, document deduplication

Difficulty: TBA
  - Reason: TBA

Skill summary: It computes a document's short fingerprint, used to find near-copies of documents, following the exact hashing steps of the team's copy-detection pipeline

Background (non-technical general description): MinHash is a technique used to summarise a document's set of text pieces (shingles) as a short fixed-size signature, so that similar documents have similar signatures. Teams that clean large text datasets, for example to remove duplicates before training language models, run it as part of a deduplication pipeline. The task defines one specific version of the scheme

## [ ] Task prompt

- Example: Our Spark dedup job and the Python reference disagree on doc 4812. I dumped its shingles, attached. Can you compute what its MinHash signature should be? 4 hashes, seed 42.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The scheme (SHA-256 codes, prime 2^61-1, seeded coefficients) is the dedup pipeline's own
    - Why bundle: Anyone who runs a MinHash dedup pipeline can use it, and it works together with the shingling and banding skills
- Unique and specific to the task prompt: No
  - Reason: It works for any shingle set, number of hashes and seed
- Reasonable: Yes
  - Reason: Checking a job against the reference signature is a real debugging need
- Why this specific skill: The signature only matches the pipeline if the coefficients and codes are computed exactly as the pipeline does
- Could other common skills do it: No
  - Reason: General MinHash knowledge gives many different schemes, and only the skill says which one this pipeline uses

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the signature and distinct count the prompt asks for. The expected values are computed from the case's shingles.json by expected_signature in signer.py, and the Distinct shingles and h<i> lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; every hash entry and the distinct count are compared exactly
- Corner cases: Extra lines in the answer are rejected, and an empty shingle list would crash the solver (min of nothing), which the skill does not define. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #52 (omar-dajani, od20): Add use cases 006-010 to the five lsh tasks
- Merged: yes
- What changed: added use cases 006-010 (MinHash signatures of shingles.json dumps: a flagged homework, a forwarded email with a repeated announcement, a single hash with seed 31337 on product-title character shingles, the Gettysburg Address in four-word windows with 24 hashes and seed 1863, an album track list; files and verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged; each new verifier computes EXPECTED with the existing solver from the case's own files.
- Review points it touches:
  - Decision (mergeable into lsh-ast-canonicalizer, technical): not addressed; the task stays separate, with five more cases.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into lsh-ast-canonicalizer (one copied-code checker of five lsh steps) | Still holds: PR #52 only adds cases 006-010; the task is still one step of the same pipeline, as separate as before. |
| Task prompt | Natural ("Our Spark dedup job and the Python reference disagree on doc 4812...") | Natural: "Our inbox deduper treats this forwarded email oddly, so I dumped its shingles. The meeting announcement is in there twice..." (007). Each new prompt gives a reason to need the reference signature (flagged homework, catalog dedup, lecture demo, unit test). |
| Skills | One sign-shingle-set skill: SHA-256 codes, prime 2^61-1, seeded a/b, exact strings | Unchanged (`skill/sign-shingle-set/SKILL.md`). |
| Verifier | expected_signature in signer.py from the case's shingles.json; exact line match | Unchanged code; verifier_006.py-010.py each call `answer(case, hashes, seed)` on the case's own shingles.json with the prompt's hashes and seed. No rule beyond the skill. |
| Use cases | 001-005 | 001-010. 007 (non-breaking spaces and curly quotes from Outlook vs the plain original: 47 distinct, 43 if normalised) and 010 (one "Café Society" in decomposed Unicode, 19 distinct vs 18) test the skill's "exact strings" rule in a new, realistic way; 006 is AST shingles with repeats (95 listed, 66 distinct). 008 (one hash, two repeated character shingles) and 009 (268 Gettysburg 4-word windows, no repeats, 24 hashes) only change size, so they are the weak cases; 009 tests nothing but scale. Real texts, no template. |
| Difficulty | TBA | Still TBA; with a short script the arithmetic is easy, and the only trap is normalising or trimming shingles (003 before, 007/010 now). |

- Open points from the staff review: Decision (merge into lsh-ast-canonicalizer): still open, PR #52 keeps the task separate. Empty shingle list crashes the solver (min of nothing, `tasks/lsh-minhash-signer/verifiers/signer.py:22`) and the skill does not define it: still open, but no case has an empty list. Difficulty TBA: still open.
- New problems: none. `./run.sh check task=lsh-minhash-signer` reports only the expected 001-005 count line.
- **Suggested decision: mergeable** — The new cases are natural and code-verified, and 007 and 010 add real exact-string traps, but the review's point stands: one step of the five-part copied-code checker, to be merged into lsh-ast-canonicalizer.
