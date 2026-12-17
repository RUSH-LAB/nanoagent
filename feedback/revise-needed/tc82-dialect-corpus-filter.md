# [ ] tc82-dialect-corpus-filter

**Decision: Revise. A real need (collecting social media posts and conversation transcripts and sorting, cleaning and counting the dialect in them), but the captures, apps and transcripts are invented. Merge with tc82's other kept tasks (tc82-dialect-corpus-filter, tc82-habitual-be-tabulator, tc82-text-stream-cleaner, tc82-transcript-normalizer) into one task with several kinds of request, and rebuild every case on real data: real public posts in a real platform's actual export or API format, and real chat and transcript exports (Zoom, WhatsApp, Discord) in their actual formats.**

Author: tr-c (tc82), PR #91
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: text filtering, corpus linguistics

Difficulty: Medium
  - Reason: Each case hides several traps the agent must apply exactly: reposts and quote posts skipped, links and @mentions removed, whole words only (no plurals or substrings), status per row and in any capitalization, a term counted once in lexicon row order, and line numbers that count note and blank lines

Skill summary: A dialect researcher asks which posts in a folder of captured social media streams use the active terms of one or more regions of their lexicon (sometimes one category, such as pronouns or food words); it lists each original post with its file, line number, author and matched terms, and the count; for example in the Pittsburgh capture `yinz` in a repost is skipped, `nebbish` is not `nebby`, and `@yinz_nation` is a handle, not speech

Background (non-technical general description): Linguists who study regional speech collect posts from social media and keep a list of the words each region uses ("yinz" in Pittsburgh, "y'all" in the South). Before analysing them they pull out the posts that really use those words, written by the person themselves, not shared from someone else

## [ ] Task prompt

- Example: I've got the last three days of our Pittsburgh capture in this folder along with my lexicon. Before I feed anything into the sketch I want to eyeball the actual posts. Which ones hit our Pittsburgh terms?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any researcher with a lexicon and captured posts can use it for any region or category
- Unique and specific to the task prompt: No
  - Reason: It works for any lexicon.csv and capture folder, not only the attached ones
- Reasonable: Yes
  - Reason: Filtering a corpus by a term list before analysis is a routine step in dialect research
- Why this specific skill: It fixes what counts as a post (not `#` notes, not `RT @`/`QT @`), what counts as a word (links and mentions removed, apostrophes kept inside words), which lexicon rows count (region, category, status per row) and the output order, so every answer lists the same posts
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the posts the prompt asks for. The expected lines are computed from the case's lexicon.csv and capture files by verifiers/dialect.py with the region and category each prompt names (verifier_0NN.py); the line format and `Matches:` are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly and in order, so a missed or extra post, a wrong line number or a wrong term order is rejected
- Corner cases: Matching follows word identity, not meaning, as the skill says: 008 counts "Brick-oven pizza" and "laid brick" as `brick`, 009 "mad at me" as `mad` and "dead tired" as `dead`, 010 "Don't poke the bear" as `poke` and "Holler at me" as `holler`. Lines in the answer are whitespace normalized (dialect.py:57)

Feedback from human on verifiers:

## Updates from student PRs

### PR #91 (tr-c, tc82): Add 5 Autono-Linguist tasks (tc82)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/dialect-corpus-filter/SKILL.md, use-cases/001-010.json with their files/, verifiers/dialect.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It lists the original posts (not reposts) in captured social media stream files that use an active term of a dialect lexicon (lexicon.csv: term, region, category, status), filtered by the regions or categories the prompt asks for (004 pronouns of Pittsburgh, Philadelphia and the Southern US; 007 New England food terms; 010 a lexicon edited in Excel)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, one region set each with different traps (expected, computed by the verifiers): 001 Pittsburgh, 15 posts (RT/QT, `nebbish`, `redd'd up`, `#yinz`, a link and a handle containing `yinz`, a restart note shifting line numbers); 002 Bay Area, 0 posts (every hit is a repost, quote, `hellacious`, `#hellagood`, `@hellafoodsf`, a link or an inactive term); 003 Philadelphia, 12; 004 pronouns of three regions, 9 (`all y'all` with `y'all`, `yous` inactive for Philly and NYC not asked); 005 Southern US with `Active`/`Inactive` capitalized and blank lines, 11; 006 Midwest and Pittsburgh, 11 (`pop` in both regions listed once, `jagoff` inactive for Pittsburgh only, curly apostrophe in `devil’s strip`); 007 New England food only, 6 (one file of only restart notes, `frappes`/`grinders` plurals); 008 New York City, 11 (`on line` vs `online`, handles); 009 every region's intensifiers, 14; 010 Appalachia from an Excel-saved lexicon with BOM, CRLF, blank and `pending review` statuses, 10. 006-010 differ in substance from 001-005 and each other. Weak: 002's whole answer is `Matches: 0`, so a reply that skips the work passes; the posts are invented (realistic handles and places, not a real capture), while the lexicon terms are real dialect words
- New problems: none blocking. Word-identity matching counts homographs as dialect use (008 `brick`, 009 `mad`/`dead`, 010 `poke`/`holler`, see Corner cases); this is the skill's stated rule, but a dialect researcher would likely not want them. `./run.sh check task=tc82-dialect-corpus-filter` fails only on the expected "exactly 001.json ... 005.json" line; all ten verifiers load and compute their answers under the task's Python (they need 3.10+, `set[str] | None`, dialect.py:21)
- **Suggested decision: done** — move from new to done: natural prompts, a general skill that states every rule the verifier applies, and answers computed by code from each case's own files; 002 (all-zero answer) is the weakest case.
