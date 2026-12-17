# [ ] tc82-transcript-normalizer

**Decision: Revise. A real need (collecting social media posts and conversation transcripts and sorting, cleaning and counting the dialect in them), but the captures, apps and transcripts are invented. Merge with tc82's other kept tasks (tc82-dialect-corpus-filter, tc82-habitual-be-tabulator, tc82-text-stream-cleaner, tc82-transcript-normalizer) into one task with several kinds of request, and rebuild every case on real data: real public posts in a real platform's actual export or API format, and real chat and transcript exports (Zoom, WhatsApp, Discord) in their actual formats.**

Author: tr-c (tc82; name not given in the PR), PR #91
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, data cleaning, time zones

Difficulty: Hard
  - Reason: Each case has 17-24 turns from three or four files in different formats, and one wrong turn fails it: the agent must convert WhatsApp local times with the right daylight saving offset (004 and 007 span a change), drop fractions of a second rather than round, resolve each name by the roster's platform rows before blank ones, skip notices, media, damaged rows and non-roster speakers, sort ties by file name and drop duplicates across exports

Skill summary: A sociolinguistics lab member has a folder of exports from one study session (Zoom transcripts, WhatsApp group chats, Discord channel exports, the lab's typed field transcripts) and a roster; the skill merges every turn into one merged.jsonl in UTC order under each speaker's study ID, for example turning the WhatsApp line "3/14/26, 3:08 PM - Tasha Greene: ..." on a phone set to Atlanta time into a 19:08:00Z turn by P03

Background (non-technical general description): Researchers who study how people talk collect conversations from many places at once: video calls, group chats, chat servers and audio recordings typed up by hand. Each app writes names and times its own way (local phone time, time since the recording started, a time with an offset), and people go by different names in each. Before analysis, everything is put into one timeline with each person under one anonymous study code

## [ ] Task prompt

- Example: hey can you merge the Mott Haven stuff into one timeline for me? it's the group chat off my phone (New York time), the Discord, and Friday's open mic transcript. roster IDs for everybody
- Natural or too structured: Natural
  - Reason: N/A; each prompt names what is in the folder and where the phone's clock was set, which the person would know and the files cannot tell

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: The roster (speakers.csv with per-platform aliases), the field transcript format (# Started header, [HH:MM:SS] ALIAS lines) and the output merged.jsonl are one lab's conventions
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any session folder of that lab, in any mix of the four export kinds
- Reasonable: Yes
  - Reason: Merging multi-platform recordings and chats into one corpus under participant codes is a routine step in sociolinguistic and oral-history fieldwork, and the formats are the real ones (Zoom's GMT-named VTT, Android WhatsApp export, DiscordChatExporter CSV)
- Why this specific skill: Without it the agent would choose its own output format, rounding, alias matching and duplicate handling; the truncation of fractions, the platform-row precedence, the tie order by file name and the duplicate rule exist only in the skill, as does the field transcript format
- Could other common skills do it: No
  - Reason: A general CSV or time zone skill can parse one format, but not map names through this roster or produce this exact merged order

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/timeline.py parses each case's own files in use-cases/files/ (zoom, whatsapp, discord, field, timeline.py:19-67), maps names through the case's speakers.csv (roster, :70) and sorts and deduplicates as the skill says (:76-102); each verifier only gives the phone's zone from its prompt (e.g. verifier_004.py: America/Chicago). Every rule it applies is in SKILL.md
- Too vague, what it would miss: Not too vague; each merged.jsonl line is compared as a JSON object with the expected one in order, and the count must match (timeline.py:116-128), so a missing, extra or misordered turn, a wrong time, ID, source or text, or an extra key is rejected; it also rejects a changed or removed input file (:111-114)
- Corner cases: Alias matching uses casefold() (timeline.py:73, :92) where the skill says "ignoring case"; the same for every alias in the cases. A WhatsApp time in the hour skipped by daylight saving would take the pre-change offset (fold=0), which the skill does not state; no case has one (004's messages around the change are at 1:47 and 1:59 AM). A run that writes the turns with different JSON spacing or key order passes, since lines are compared as parsed objects

Feedback from human on verifiers:

## Updates from student PRs

### PR #91 (tr-c, tc82): Add 5 Autono-Linguist tasks (tc82)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/transcript-normalizer/SKILL.md, use-cases/001-010.json with their files/, verifiers/timeline.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It merges Zoom VTT transcripts, WhatsApp chat exports, Discord CSV exports and field transcripts into one chronological UTC timeline with every speaker under their study ID from a roster; the phone's time zone is told in the prompt (004 spans the night daylight saving time starts in Chicago; 010 has two overlapping WhatsApp exports)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all computed by timeline.py from the case's files (17-24 turns each). 006-010 differ in substance from 001-005 and from each other: 006 a hybrid session (room recorder, Zoom, Discord) whose Zoom room account "Boyle Heights Rec Center" is not in the roster, and whose UTC date rolls over (Zoom 2026-06-12 01:40 UTC); 007 crosses the end of daylight saving on Nov 1 (Discord -04:00 then -05:00), with a multi-line WhatsApp poem holding a blank line, notices, `<Media omitted>` and a non-roster member (Jaylen); 008 two Zoom calls, an upper-case "WALT BRANDT" cue and a multi-line cue, Denver time; 009 a Discord export with +01:00 offsets (pulled in London), a row with a damaged date and one with only an attachment, field aliases typed in lower case and a "?:" speaker; 010 two overlapping WhatsApp exports from two phones that save the same people under different names, so the duplicates are found only through the roster, and by the file-name rule the turns kept are from "... (1).txt" (a space sorts before "."). Checked by changing one rule at a time in timeline.py: dropping duplicate removal changes 003 and 010, rounding instead of truncating changes 001-009, a fixed standard offset changes 001, 003, 004, 007, 008 and 010, keeping `<Media omitted>` changes 001, 003, 004, 007 and 010, and preferring blank-platform rows changes only 005. Weak: the data are constructed fixtures (a fictional "Autono Lab" and its participants), and some files carry authoring hints such as "# Transcribed by: K. Nguyen (lowercase initials, sorry!)" (use-cases/files/009/seventh-ward-porch-0517.txt:4); the mixed date format "16/05/2026 23:02" in one row of 009's Discord CSV is not something DiscordChatExporter produces within one file.
- New problems: none blocking. `./run.sh check task=tc82-transcript-normalizer` fails only on the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: done** — move from new to done: natural prompts, real export formats, skill rules that change the answers across cases, and a verifier that computes every answer from the case's own files; the platform-precedence rule is tested by 005 alone, and 009's damaged row could be made more realistic.
