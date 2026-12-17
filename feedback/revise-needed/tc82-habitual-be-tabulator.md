# [ ] tc82-habitual-be-tabulator

**Decision: Revise. A real need (collecting social media posts and conversation transcripts and sorting, cleaning and counting the dialect in them), but the captures, apps and transcripts are invented. Merge with tc82's other kept tasks (tc82-dialect-corpus-filter, tc82-habitual-be-tabulator, tc82-text-stream-cleaner, tc82-transcript-normalizer) into one task with several kinds of request, and rebuild every case on real data: real public posts in a real platform's actual export or API format, and real chat and transcript exports (Zoom, WhatsApp, Discord) in their actual formats.**

Author: tr-c (tc82), PR #91
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: counting, text analysis of conversation transcripts (sociolinguistics)

Difficulty: Medium
  - Reason: The work is one script over 3-4 short transcripts, but it must follow the sheet's slot syntax exactly: `*ing` wildcards, `not_after` exclusions, matches of one marker sharing a word counted once, quotes (unclosed ones included) and parentheses removed, `INT` speakers dropped, `0` lines for speakers with turns, and mapping the person's marker names ("double modals") to the sheet's ("multiple modals")

Skill summary: Counts dialect markers (habitual be, negative concord, completive done, double modals, finna) per speaker, per transcript and overall in conversation transcripts, using the person's marker sheet, and flags speakers at or above a threshold

Background (non-technical general description): Linguists who study how people talk record conversations (oral histories, barbershop talk, podcasts, focus groups), transcribe them, and count how often each speaker uses features of their dialect, such as "she be working" for something that happens regularly, or "ain't nobody" with two negatives. They keep a marker sheet of the word patterns they count. The tally per speaker tells them whom to bring back for follow-up interviews or to quote in a paper. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: I finished transcribing the three Atlanta oral history sessions and they're in this folder with my marker sheet. Can you tally every marker on the sheet for each speaker, session by session and overall, and flag anybody who hits 8 or more? Those are the folks I want to bring back for longer follow-up interviews.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It is a project's own coding protocol: the marker sheet's slot syntax, `not_after` and the overlap, quote and interviewer rules decide the counts
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any marker sheet in this format and any transcripts with `[hh:mm:ss] ID:` turns
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Without it the agent would count markers by its own linguistic judgement; the skill fixes how the sheet's patterns are read and what is left out, so every count is reproducible
- Could other common skills do it: No
  - Reason: A general text-search or regex skill does not know the slot syntax, `not_after`, the one-occurrence-per-shared-word rule or the quote and `INT` exclusions

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/markers.py reads each case's markers.csv and transcripts, applies the skill's rules (asides and quotes removed, curly apostrophes plain, slot matching, `not_after`, overlapping matches of one marker merged, `INT` skipped) and compares every answer line exactly; each verifier only names the case, threshold and asked markers from the prompt. No rule beyond the skill
- Too vague, what it would miss: Not too vague; every per-file count, per-marker count, total and the flagged list must match line for line
- Corner cases: The verifier removes notes and quotes in one left-to-right pass (`markers.py:11`), so whichever opens first swallows the other when they nest, which the skill leaves open; no case nests them. In 009 "I'm fixing to go try it" is not finna by the sheet (only finna/fixna/fitna), though a linguist might count it; the skill's "count the sheet's rows" decides it. In 003 and 010 the person says "double modals" and the answer must use the sheet's name "multiple modals"

Feedback from human on verifiers:

## Updates from student PRs

### PR #91 (tr-c, tc82): Add 5 Autono-Linguist tasks (tc82)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/habitual-be-tabulator/SKILL.md, use-cases/001-010.json with their files/, verifiers/markers.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It tallies dialect markers (habitual be, negative concord, double modals and others from a marker sheet) per speaker, per transcript and overall in conversation transcripts, and flags speakers at or above a threshold the prompt gives (8, 5, 4); some cases ask for a subset of markers (007 habitual be only, 010 negative concord and double modals), and 004 leaves out quoted speech
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, each 3-4 transcripts plus a marker sheet (five sheet variants: some drop finna, 010 has a BOM). Each case adds its own trap: 001 every marker with `not_after` ("Can I be honest"), 002 nobody flagged, 003 forwarded advisor email and "double modals" naming, 004 podcast quotes and no `INT`, 005 interviewers left out, 006 an unclosed quote, 007 modal contexts ("will be starting", "might be waiting"), 008 overlapping rows ("they be taking") counted once, 009 handles as speaker IDs and marco504, whose turns are only `(inaudible)` or `(laughs)` (0 lines), 010 Word export with curly apostrophes and quotes. Same structure throughout, but each changes a rule the answer depends on. Weakest: 002 (habitual be only, no special trap beyond nobody reaching 7).
- New problems: The transcripts are invented (369 lines over 33 files, 8-19 lines each, an "Autono-Linguist transcript" header) and far denser in markers than real conversation; realistic in form, not real recordings. `./run.sh check task=tc82-habitual-be-tabulator` fails only on the expected 001-005 count line; all ten verifiers compute their EXPECTED (e.g. 001 flags P03, P07; 009 flags big_easy_bert, nola_kayla).
- **Suggested decision: mergeable** — Natural prompts, a custom skill whose rules decide every count, and a deterministic verifier computed from each case's own files; move from new to mergeable.

