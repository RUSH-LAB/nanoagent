# [ ] tc82-cms-error-auditor

**Decision (suggested by AI): technical. Checking a Count-Min Sketch's reported counts against exact counts from the raw captures is a real job for a researcher running a streaming pipeline, but it is data-engineering quality control, not an everyday need, and the cases are a few dozen posts where no one would build a sketch**

Author: tr-c (tc82; name not given in the PR)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: validation, streaming data structures

Difficulty: Medium
  - Reason: Counting is one short script, but the answer is exact only if the agent follows every tokenizing step (curly apostrophes, URLs and mentions before lowercasing, apostrophes trimmed, minimum length, stopwords), reads only the listed shards, skips reposts and broken lines, spots stale query terms, and uses the config's epsilon over width

Skill summary: Recounts every queried word exactly from the post captures a Count-Min Sketch was built from, and flags each estimate that comes in under the true count or above the sketch's error bound (epsilon times the total number of words)

Background (non-technical general description): A researcher studying regional slang ("yinz", "y'all", "hella") collects social media posts and counts words with a Count-Min Sketch, a compact counter that saves memory by allowing a small, bounded over-count and never an under-count. When a run crashes, is rerun or is resized, the researcher wants to know whether its numbers can still be trusted: count the words exactly from the saved posts, the same way the counter splits them into words, and see which reported counts break those two promises. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Our Pittsburgh pilot sketch finished overnight and some of the numbers look high to me. Slippy comes back as 10 and I'd swear I only saw it a handful of times. Can you audit the estimates against the raw shards and tell me which ones break the sketch's guarantees?
- Natural or too structured: Natural
  - Reason: Short messages in a researcher's voice about the folder they have (a crash, a rerun, a resized sketch, an advisor's forwarded request in 003), with no rule restated; they assume the reader knows what a sketch and shards are

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It encodes one lab's ingest rules (its shard line format, tokenizer order, stopword and repost handling) and the audit of one data structure
    - Why bundle: N/A
- Unique and specific to the task prompt: Yes
  - Reason: Only someone auditing this kind of word-count sketch over these capture files would use it
- Reasonable: Yes
  - Reason: The two checks are the real Count-Min guarantees (no underestimate; error at most epsilon times N), and every rule that changes an answer (tokenizer order, stale terms, which shards count, epsilon over width, rounding of the bound) is stated
- Why this specific skill: Without it the agent cannot know how the ingest tokenizes, so its exact counts would not match the sketch's
- Could other common skills do it: No
  - Reason: A general counting or data-analysis skill does not know this ingest's tokenizer or the sketch's bound

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: cms.py computes the exact counts, N, the bound and each row's status from the case's own files with the skill's rules, and checks every answer line exactly
- Too vague, what it would miss: Not too vague; every count, error, status and both totals are compared
- Corner cases: The bound is ε·N in Decimal from the epsilon as written, so 001's errors equal to the bound are OK as the skill says; a post cut inside its text would count (see New problems); otherwise none found

Feedback from human on verifiers:

## Updates from student PRs

### PR #91 (tr-c, tc82): Add 5 Autono-Linguist tasks (tc82)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/cms-error-auditor/SKILL.md, use-cases/001-010.json with their files/, verifiers/cms.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It audits a Count-Min Sketch's token estimates (estimates.csv, cms_config.json or .yaml) against exact counts from the raw capture shards it was built from, flagging underestimates and errors past epsilon times N; cases include a shard in the folder the sketch never ingested (004), a capture outage and a rerun ingest (007), and a shrunk sketch (010)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Verifier: `verifiers/cms.py` computes every case's EXPECTED by code from the case's own config, shards and estimates.csv (`audit`, cms.py:49-72), with the skill's tokenizer and bound; each verifier_NNN.py is three lines calling it. It compares every answer line exactly, after stripping whitespace. No rule beyond the skill found. `./run.sh check task=tc82-cms-error-auditor` reports only the expected "001.json ... 005.json" line.
- Use cases: 001-010 differ in substance: 001 estimates past the bound and three exactly on it (bound 5.00, errors of 5 are OK); 002 underestimates after a crash; 003 no epsilon, bound from e/width (11.01); 004 a fourth shard in the folder not listed in the config; 005 stale terms (capitalized, two-word, a stopword); 006 reposts and handles kept, `rt` and `wkyc` counted, a curly apostrophe, a term never seen; 007 an outage shard of notes only, a term under the minimum length 3, one OVER; 008 case-sensitive config, cased spellings UNDER; 009 one UNDER on `y'all` (curly apostrophes), a cut-off line (national-2026-12-13.txt:5); 010 width 30 that no longer matches epsilon 0.01, nine OVER. Prompts are each written by hand, no template. Weak spots: 003 and 004 end with no violation at all, and 004's only trap is the unlisted shard; no case has a listed shard missing from the folder, which the skill says must give no answer.
- New problems: the data is far from real use. Each case counts 15 to 32 hand-written posts (97 to 250 tokens) and a sketch of width 136 over a vocabulary of a few hundred words; nobody builds a Count-Min Sketch for that, and the estimates are typed to land on, above or below the bound, so the "sketch" never existed. A cut-off line is dropped only when it no longer matches the post pattern (cms.py:13, 45); a post cut off inside its text would still count, while the skill calls "a write cut off partway" not a post. The only such line, national-2026-12-13.txt:5, is cut inside the timestamp, so no answer changes; a nit.
- **Suggested decision: technical** — The task is well specified and fully code-verified, but auditing a probabilistic counting sketch is a data-engineering job for researchers, not an everyday request, and the tiny hand-made captures are not what such a person would have; move from new to technical.
