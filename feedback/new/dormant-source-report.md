# [ ] dormant-source-report

**Decision (suggested by AI): revise-needed. A real data-team question with a sound skill and a verifier that recomputes the answer and replays the API record, but all ten cases share one byte-identical catalog and usage log, and 006-010 add only period and team filters on it (008 and 009 are team slices of 001's and 003's quarter)**

Author: am555 (tonylexfi) and fs72 (Federico-Shih)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: data analysis, paged rate-limited API

Difficulty: Medium
  - Reason: The agent has to page a rate-limited API (4 calls a minute, cursors that expire after 120 seconds) through 4 pages of listings and 6-12 pages of events, turn a fiscal quarter or half into days (fiscal years start February 1), then count only downloads, leave out the catalog-probe's, credit an outdated id to the end of its superseded_by chain, and skip listings added during the period or already superseded

Skill summary: Someone on a data team asks which catalog sources nobody downloaded over a period, usually to retire them; the skill pages the catalog's listings and the period's usage events through tools/usage.py, waits when rate limited, turns the named fiscal quarter, half or calendar months into days, counts each current source's downloads (no views or previews, no catalog-probe, an outdated id's downloads go to its current replacement) and lists the dormant ones with their owning team; for example, in fiscal Q3 2026 (August-October) nine sources across five teams had no download, among them src-102 (NOAA Storm Events, climate) and src-136 (Zillow Home Value Index, finance)

Background (non-technical general description): Organizations keep a catalog of the datasets their teams use and pay to store them. Before a storage contract or budget review, a team asks which of its datasets nobody downloaded in a quarter, so they can drop them. The catalog's usage log has to be read page by page through a service that only answers a few requests a minute, and its own availability checks, views and renamed datasets have to be handled so the count is fair

## [ ] Task prompt

- Example: Which of our sources had no downloads at all in Q3 2026? We're trying to retire whatever nobody is using before the storage contract renews, so I need the full list across every team, with who owns each one.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It is written for one catalog's usage API (its tools/usage.py commands, its listing and event fields, the catalog-probe user) and one organization's fiscal calendar starting February 1
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It answers any period and any set of teams over that catalog, not one prompt
- Reasonable: Yes
  - Reason: Finding unused datasets before retiring them is routine data-platform housekeeping, and paging a rate-limited usage API is how such logs are read
- Why this specific skill: It fixes what a model would otherwise guess: the fiscal calendar, that only downloads count, that the probe is not usage but pipelines are, that an outdated id's downloads go to the end of its superseded_by chain, and that new or superseded listings are never reported
- Could other common skills do it: No
  - Reason: The API, the fiscal calendar and the counting rules belong to this catalog

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the list of dormant sources with owners that the prompt asks for. verifiers/dormant.py computes the expected lines from the case's own .usage/session.bin (the starting session) with the skill's rules; each verifier_NNN.py only gives the period and teams named in the prompt. It also replays the recorded calls through the skill's own usage.py and requires the result to equal the final session (so .usage was not edited) and the listings and every day of the period to have been read to a last page; both are stated in the skill (".usage ... its record of your calls is checked" and the Output format)
- Too vague, what it would miss: Not too vague; the answer lines are compared as a set, exactly. It cannot tell whether the agent read .usage directly, since reading leaves no trace; an agent that decoded it would still have to page the API to pass
- Corner cases: The superseded_by chain has two hops (src-110 -> src-128 -> src-139); 005 is a None answer; 006 names calendar months, and reading it as fiscal Q3 gives src-105 instead of src-106; 007 is a fiscal half (12 event pages); 010 asks for two teams. Reading a wider date range than the period counts, since every day of a fully read range is marked read

Feedback from human on verifiers:

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: New task: env/, skill/find-dormant-sources/SKILL.md with tools/usage.py (a rate-limited usage API read from the case's .usage/session.bin), use-cases/001-010.json, verifiers/dormant.py and verifier_001-010.py. It lists the catalog sources nobody downloaded over a fiscal period, with their owners
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### PR #97 (Federico-Shih, fs72): fs72: task fixes, two new tasks, and claude-onepass's comparison on them
- Merged: yes, through PR #83: every commit of #97 is in #83, so after #83's merge nothing of #97 was left to merge
- What changed: same task changes as PR #83: New task: env/, skill/find-dormant-sources/SKILL.md with tools/usage.py (a rate-limited usage API read from the case's .usage/session.bin), use-cases/001-010.json, verifiers/dormant.py and verifier_001-010.py. It lists the catalog sources nobody downloaded over a fiscal period, with their owners
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 all attach the same file: use-cases/files/001-010/.usage/session.bin are byte-identical (md5 5b18ecf6...), 40 listings and 1,325 events, so the cases differ only in period and teams. Periods repeat: 001 and 008 are fiscal Q3 2026, 003, 005 and 009 fiscal Q1 2026, 002 and 010 fiscal Q2 2026; 008's answer (src-126, src-138 energy) is 001's answer filtered to energy, 009's (src-109 mobility) is 003's filtered to mobility. 006 (calendar July-September) and 007 (fiscal half) are the only new periods. Rules each case exercises (a mistake that changes its answer): counting the probe changes only 001, 003, 008, 010; ignoring the superseded_by redirect only 001, 003, 009; reporting listings added in the period only 001, 002, 003, 005, 008; 004, 006 and 007 change only on views or the period. The listing names are real public datasets (NOAA, ERA5, CMS, EIA), but the users and events are invented. Expected answers: 001 nine sources; 002 src-102, src-107; 003 five; 004 src-123; 005 None; 006 src-102, src-106; 007 src-135; 008 src-126, src-138; 009 src-109; 010 src-117, src-118, src-132, src-135. `./run.sh check task=dormant-source-report` fails only on the expected 001-005 line
- New problems: one shared session for all ten cases makes 006-010 the same catalog asked again with other filters; 008 and 009 add no rule beyond 001 and 003. Each new case needs its own catalog and usage log (other teams, supersessions, probe schedule), or 008 and 009 should be replaced with cases that exercise a different rule. The prompts are natural; nothing else found
- **Suggested decision: revise-needed** — move from new to revise-needed: the skill and verifier are sound, but the ten cases reuse one data file and two of the new ones are subsets of old ones
