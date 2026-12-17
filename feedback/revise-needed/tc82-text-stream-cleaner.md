# [ ] tc82-text-stream-cleaner

**Decision: Revise. A real need (collecting social media posts and conversation transcripts and sorting, cleaning and counting the dialect in them), but the captures, apps and transcripts are invented. Merge with tc82's other kept tasks (tc82-dialect-corpus-filter, tc82-habitual-be-tabulator, tc82-text-stream-cleaner, tc82-transcript-normalizer) into one task with several kinds of request, and rebuild every case on real data: real public posts in a real platform's actual export or API format, and real chat and transcript exports (Zoom, WhatsApp, Discord) in their actual formats.**

Author: tr-c (tc82); name not given in the PR
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: text processing, corpus preprocessing

Difficulty: Medium
  - Reason: Each step is fully specified and a short script does it, but the answer is exact to the token, so the traps decide it: steps run in the config's order even when it looks wrong (003, 006, 007, 010), punctuation glued to a token stops expansion (`can't,` in 006), curly apostrophes split without normalize_quotes (005), only an exact `RT @` is a repost (008), a step not listed does not run (002, 009 has no lowercase), empty and fully dropped shards (004), half-up rounding

Skill summary: A sociolinguistics researcher whose cleaning script crashed or whose preprocessing box is down asks to clean a folder of captured social media stream shards exactly as their pipeline_config.json says (strip URLs, mentions or hashtags, normalize quotes, lowercase, strip punctuation, expand contractions, remove stopwords, in the listed order, dropping reposts if set) while never expanding or removing the protected dialect terms; it writes the cleaned shards to the config's output folder and reports each shard's posts, kept posts and tokens before and after with the percentage reduction, plus a total; for example, three Atlanta shards go from 261 tokens to 128, 51.0% fewer, with y'all, ain't, finna and habitual be kept

Background (non-technical general description): Researchers who study regional dialects (Southern, Pittsburgh, Philadelphia, New Orleans speech and so on) collect public posts from a region and count how often words appear. Before counting, they clean the posts: links, @-names and filler words like "the" are removed, and shortened forms like "don't" are spelled out. A normal cleaner would also throw away exactly the dialect words they study, such as "y'all" or "ain't", so they keep a list of protected words the cleaner must leave alone. The cleaning settings live in a small configuration file, and the order of the steps changes the result. The researcher also reports how much each day's file shrank in their methods section

## [ ] Task prompt

- Example: My cleaning script keeps crashing on the Atlanta shards and I don't have time to debug it before the frequency run. The config and both word lists are in the folder with the shards. Can you clean them the way the config says, write them out, and tell me how much each shard shrank and overall?
- Natural or too structured: Natural
  - Reason: Short requests a researcher would send, with the config, word lists and capture files as the attached folder; no rule restated. 003 ("Leave it however it is for now, I want this run to line up with last week's") and 010 ("Reposts stay in for this batch, I already set that") point at the trap but read as real remarks

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It is tied to one capture format (`[date time] @handle: text`, `#` notes) and one config schema with nine named steps whose exact behavior it defines
    - Why bundle: N/A
- Unique and specific to the task prompt: Yes
  - Reason: It covers only this pipeline's config keys and step names
- Reasonable: Yes
  - Reason: Config-driven cleaning with a protected-terms list is how dialect corpora are prepared; each step is stated precisely (token = whitespace run, punctuation and all; `RT @` exact; empty posts dropped; half-up rounding)
- Why this specific skill: It fixes what each step does and that the config's order is followed literally, so the cleaned lines and token counts are one exact result
- Could other common skills do it: No
  - Reason: A general text-cleaning skill would reorder steps sensibly, lowercase anyway or strip protected words, and give different counts

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/cleaner.py reads each case's original config, word lists and shards from use-cases/files/<case>/ and runs the steps in the config's order (clean(), :18-42), then builds each cleaned file and answer line (expected(), :56-70). check_cleaned() requires every original file byte for byte, each `<output_dir>/<shard>` line by line, and every answer line exactly (:80-104). Every rule it applies is stated in SKILL.md
- Too vague, what it would miss: Not too vague; it compares every cleaned line and every count. It does not reject extra files the agent writes in the workspace, which the skill does not forbid
- Corner cases: A capture line that is neither a post, a `#` note nor blank is silently skipped by the POST regex (:9, :62); no case has one. Output files are read with strip and blank lines ignored (:90), so trailing spaces, missing final newline or a BOM pass although the skill says one line per post ending with a newline. Mentions and hashtags use ASCII A-Z only (:24-28), as the skill says

Feedback from human on verifiers:

## Updates from student PRs

### PR #91 (tr-c, tc82): Add 5 Autono-Linguist tasks (tc82)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/text-stream-cleaner/SKILL.md, use-cases/001-010.json with their files/, verifiers/cleaner.py and verifier_001-010.py, each computing EXPECTED from the case's own files. It runs a configured cleaning pipeline (pipeline_config.json, protected_terms.txt, stopwords.txt) over captured social media stream shards, writes the cleaned shards where the config says, keeps protected dialect terms, and reports each shard's tokens before and after and the total; cases include a rate-limited capture that wrote no posts and a shard where every post is dropped (004)
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, ten regions with hand-written but realistic posts and accurate dialect terms; each case's trap is different: 001 full pipeline (Atlanta) with a link-only and an emoji-only post dropped; 002 an old shard not listed, no expand step, reposts kept as `rt ...`; 003 steps shuffled so URLs become `https co ...` tokens and mentions survive, shards out of date order; 004 a 0-post shard (0.0%) and a fully dropped shard (100.0%, empty file); 005 no normalize_quotes so `y’all` splits; 006 expand before lowercase and punctuation (`can't,` not expanded, `a-goin` split); 007 stopwords before expansion so expansions survive, nested output_dir; 008 repost look-alikes (`rt @`, `RT@`, quoted `"RT @`, `RT if`, `QT @`); 009 no lowercase step, capitalized and padded protected list, reversed shard order; 010 unhash before strip_hashtags, `HTTPS://`, `www.` not a URL, four shards. No template: prompts and situations differ. Weakest: 002 and 005 are closest to 001 (standard order, one twist each). `./run.sh check task=tc82-text-stream-cleaner` fails only on the expected "exactly 001.json ... 005.json" line
- New problems: none in the verifier; the posts and handles are made up rather than captured, though realistic (allowed for hand-made data)
- **Suggested decision: technical** — move from new to technical: the task is sound and code-verified with ten distinct cases, but running a config-defined NLP cleaning pipeline and token counts is a programmer's preprocessing job, not an everyday request.
