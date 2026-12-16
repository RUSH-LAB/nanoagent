# [ ] daily-distinct-counter

**Decision: Drop (staff accepted the AI review, 2026-12-16). Counting distinct (UTC day, ID) pairs in a CSV is the "general coding exercise" of write-task section 1a (its example is "counting pairs in a CSV"), and the skill's own rules that change answers (opaque IDs in 003 and 006) go against what the prompts ask**

Author: Raghav Reddy Bollam (raghavbollam, rrb6)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: counting, activity logs

Difficulty: Easy
  - Reason: One short script: read CSVs, skip bad rows, convert each timestamp's explicit offset to UTC, count distinct IDs per day in the range. No tz database is needed (every offset is written out, even in the DST case 007), and the files have 5 to 13 rows each

Skill summary: It counts how many different users were active on each UTC day of a date range, from one or more event exports, with rules for bad rows, time zones and IDs

Background (non-technical general description): Websites and apps log every action a user takes, so the raw export has many rows per person. A report on how many people used something each day ("daily active users") has to count each person once a day, not each event. Exports from different offices are often in local time, so a day must be chosen after converting to one common clock (UTC). The exact rules are in the skill

## [ ] Task prompt

- Example: The attendance chart for our January workshop shows page views instead of people. Could you give me the daily headcount for January 12 through 14, 2026, from the portal activity export?
- Natural or too structured: Natural, except 006 and 003
  - Reason: The prompts read like real requests, but the files are small fixtures built around one edge case each (004: a malformed row of every kind in a row; 009: .999 and .001 around midnight in +05:30 and +05:45). In 006 the prompt asks "how many different readers" while the answer counts the same reader at two branches twice

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: Its rules (skip rows without exactly two fields or without a timezone, keep IDs as opaque strings, combine exports before counting) are this skill's own conventions
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any timestamp,user_id export and any date range
- Reasonable: No
  - Reason: Without the skill a model would write the same script; the only rules that change answers beyond that are the opaque-ID ones, which contradict the prompts of 003 and 006
- Why this specific skill: It fixes how bad rows, missing offsets and differently written IDs are handled, and the answer-block format
- Could other common skills do it: Yes
  - Reason: Any CSV or data-analysis skill counts distinct users per day; only the ID and skip conventions differ

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/daily.py computes each day's count from the case's own CSVs (listed in the case JSON) with the skill's rules: csv.reader, exactly two fields, stripped non-empty ID, the skill's timestamp pattern, conversion to UTC, inclusive range. Only the date range is typed in each verifier_NNN.py, from the prompt. It compares every day's line and the row count
- Too vague, what it would miss: Not too vague; every day's count must match. It accepts spaces around the colon, which the skill's format does not allow
- Corner cases: 008's answer is 0 on all three days, so "the portal was offline, so zero" passes without reading the file. 004's 04-07 and 04-08 are 0 only because every row those days is malformed

Feedback from human on verifiers:

## Updates from student PRs

### PR #98 (raghavbollam, rrb6): Raghav Reddy Bollam (rrb6) - task submissions
- Merged: yes (new task, replacing the student's dropped gitignore-decision-explainer). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/, skill/count-daily-users/SKILL.md, use-cases/001-010.json with files/ (CSV exports with a timestamp,user_id header), verifiers/daily.py and verifier_001-010.py, each computing EXPECTED from the case's own CSVs. The skill counts distinct users per UTC day over the requested date range, combining several exports, reading CSV quoting, skipping rows without exactly two fields, blank IDs and timestamps that are invalid or have no time zone, converting to UTC before choosing the day; output one 'YYYY-MM-DD: count' line per day, zero days included. Cases: 002 local-time desks over New Year's; 003 IDs with leading zeros; 004 a recovered partial export with malformed rows; 005 separate web and mobile exports; 006 logins that include the branch ('Park, Jo (Central)' and 'Park, Jo (East)' count as two IDs); 007 the DST clock change; 008 a cutover export with traffic outside the range; 009 leap day 2024 with +05:30/+05:45 offsets; 010 three exports with buffered retries
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: a read of the files found 004's and 009's CSVs are built as edge-case fixtures (one malformed row after another; timestamps at .999/.001 around midnight in +05:30), and in 006 the skill's opaque-ID rule counts one reader at two branches twice while the prompt asks for 'different readers'; the job is counting distinct pairs in a CSV, which write-task's section 1a lists as a general coding exercise
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, one edge case each, no template in the prompts but tiny fixture files (5-13 rows). Expected (from daily.py): 001 4/2/1, 002 2/3, 003 4/2, 004 2/0/0/1, 005 3/3/2, 006 4/2, 007 1/4/2, 008 0/0/0, 009 2/3/1, 010 2/3/0/3/4/1/2. Weak ones: 003 (`files/003/badge_activity.csv` counts `0041`/`41` and `RD7`/`rd7`/`RD 7` as different badges, while the prompt says the spreadsheet mangled IDs, so a person expects them merged); 006 (`files/006/terminal_signins.csv`: "Park, Jo (Central)" and "Park, Jo (East)" count as two readers though the prompt asks for "different readers"); 008 (all zeros); 004 and 009 (rows built as test fixtures). 010's `spare_kiosk.csv` holds only the header. 007's "clock change" needs no DST knowledge, since every row carries its offset.
- New problems: the verifiers need Python 3.11+ (`from datetime import UTC`, `verifiers/daily.py:6`); they run under the task's env (requires-python >=3.13), not under the system Python 3.9. `./run.sh check task=daily-distinct-counter` fails only on the expected 001-005 count line; all ten verifiers load under Python 3.12 and give the counts above.
- **Suggested decision: unreasonable** — move from new to unreasonable: it is the "counting pairs in a CSV" general coding exercise of write-task section 1a, and the rules where the skill matters (opaque IDs) make 003 and 006 contradict their own prompts.
