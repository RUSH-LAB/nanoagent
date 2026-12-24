# [ ] lsh-band-matcher

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../../appendix/stale/feedback/technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: listing the documents whose fingerprints match a new one on some part, as possible copies; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, document deduplication

Difficulty: TBA
  - Reason: TBA

Skill summary: Each document has a short fingerprint; it splits the fingerprints into parts the same way, and lists the documents that match a given document on at least one part, as possible near-copies

Background (non-technical general description): Locality-sensitive hashing (LSH) is a technique for quickly finding near-duplicate documents among very many without comparing every pair. Each document is summarised as a short MinHash signature, which is split into bands, and documents that match in a band become candidates. Data teams use it for deduplicating large text collections

## [ ] Task prompt

- Example: Our near-duplicate check dumped its MinHash signatures (128 permutations), attached. With our usual 32 bands of 4 rows, which documents would come up as candidates for the new one, incoming-0219-03, and in which bands?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the pipeline's own signature dump format and its bucket rule (band number plus values, hashed with SHA-256), and the bad-signature rule
    - Why bundle: Anyone running LSH banding on MinHash signatures can use it, and it works together with the signing and shingling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any query document and any bands x rows layout
- Reasonable: Yes
  - Reason: Finding which documents come up as candidates is the core step of near-duplicate detection
- Why this specific skill: The bands are consecutive runs and the bucket and ordering rules are the pipeline's own
- Could other common skills do it: No
  - Reason: General LSH knowledge does not give the ordering of candidates, the error case or the answer format, which exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the candidates and their shared bands the prompt asks for. The expected lines are computed from the case's signatures.jsonl by the solver in bands.py and candidates.py, and the order, Error and none lines are all in the skill's Output format
- Too vague, what it would miss: Not too vague; every doc_id, every shared band, the order and the Error line are compared exactly
- Corner cases: Lines are compared with no whitespace normalizing, so "bands 0,3,7" is rejected although the meaning is right. Ties are sorted by Python string order (candidates.py via bands.py:37), so an uppercase id sorts before a lowercase one while the skill says alphabetically. An id containing " has " would break the Error name parsing (candidates.py:26)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #52 (omar-dajani, od20): Add use cases 006-010 to the five lsh tasks
- Merged: yes
- What changed: added use cases 006-010 (band candidates from MinHash signatures: wire stories at a small paper, shop listings at 8 bands of 8 rows, an interrupted knowledge-base re-index, an essay against a department's similarity check, a banana bread post's SEO duplicates; files and verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged; each new verifier computes EXPECTED with the existing solver from the case's own files.
- Review points it touches:
  - Decision (mergeable into lsh-ast-canonicalizer, technical): not addressed; the task stays separate, with five more cases.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into lsh-ast-canonicalizer (technical), one step of the same copied-code checker | Still holds: PR #52 only adds cases 006-010; skill, 001-005, bands.py and candidates.py are unchanged, and the task is still one LSH banding step. |
| Task prompt | Natural | Natural, and more varied than 001-005: "Hi! I run the web desk at a small paper in eastern Kentucky and I'm trying to get our duplicate checker to stop us from publishing the same wire story three times..." (006). Each new prompt states its bands x rows and query id in plain words. |
| Skills | Consecutive-run bands, SHA-256 bucket of `<j>\|values`, most-shared-bands then doc_id order, Error on a bad signature, answer format | Unchanged. |
| Verifier | Code: bands.py/candidates.py compute the lines from the case's signatures.jsonl | Still code: each verifier_006-010.py calls `expected(case, "signatures.jsonl", query, b, r)` on the case's own file; no rule beyond the skill. |
| Use cases | 001-005 | 001-010. New ones differ in substance: 006 three candidates with a 6-6 tie (member-… before web-…), 20x5 layout; 007 no candidate although the 16 oz listing equals the query on 50 of 64 values (no band fully equal), against the user's stated expectation; 008 the query itself has 96 values instead of 128 (Error on the query, while 005 had a document short); 009 200 values in 50x4, single-band candidates incl. the last band 49; 010 a tie where string order puts post-1187 before post-984. Signatures are synthetic (no source texts), like 001-005. 008 is the weakest: same Error rule as 005. |
| Difficulty | TBA | Easy to medium: a short script over one small JSONL file; the traps are 007's "expected" candidate, 008's query-first error and 010's string-vs-numeric tie. |

- Open points from the staff review:
  - Exact line comparison with no whitespace normalizing ("bands 0,3,7" rejected): still open, `tasks/lsh-band-matcher/verifiers/candidates.py:38` compares `line != right` after only `strip()`.
  - Python string order vs the skill's "alphabetically" for uppercase ids: still open (`bands.py:37`), but every new doc_id is lowercase, so no case is affected; 010 relies on character order (post-1187 < post-984), which matches "alphabetically".
  - " has " in an id breaking the Error name (`candidates.py:26`): still open, no new id contains it.
  - Merge into lsh-ast-canonicalizer: not addressed.
- New problems: 008's story says the re-index left some articles without the new signatures, but it is the new draft (the query) that has the old 96-value length, along with kb-0147 and kb-0088 (`use-cases/files/008/signatures.jsonl`); slightly odd, not wrong. Otherwise none; `./run.sh check task=lsh-band-matcher` reports only the expected 001-005 count line.
- **Suggested decision: mergeable** — The new cases are natural and code-checked and add real traps (007, 010), but the task is still one technical step of the lsh copied-code checker and belongs in that merge.
