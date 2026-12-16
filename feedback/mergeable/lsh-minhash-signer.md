# [ ] lsh-minhash-signer

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: computing a document's short fingerprint (MinHash) with the team's hashing steps; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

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
