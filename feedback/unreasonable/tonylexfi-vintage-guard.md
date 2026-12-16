# [ ] tonylexfi-vintage-guard

**Decision: Drop. Not concrete enough as an everyday need: finding which version of a number was the latest known at a past moment is niche forecasting work (backtesting a model), the St. Louis Fed's ALFRED database already gives past versions of public figures for any date, and with the release log attached it is a basic filter (versions published by the moment, the latest for each month), like pt-news-asof and pt-purged-walkforward**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, economic data

Skill summary: It finds which version of a number was the latest one known at a given moment in the past: government figures such as the monthly US jobs count are first published as an estimate and then corrected in later months; an economist testing a forecast model asks what each month's figure was believed to be at a past moment, so the model is judged only on what it could have known then; from a log of every version published and when, it picks for each month the latest version published by that moment; for example, total US jobs for August 2024 were first published on September 6 as 158,779 thousand, corrected on October 4 at 12:30 UTC to 158,851 and on November 1 to 158,770, so at 12:30 UTC on October 4 the figure was 158,851 (a version published at exactly the moment counts)

Background (non-technical general description): Economic statistics such as employment or inflation figures are published and then revised several times, so the number known for a month changes as time passes. Forecasters testing a model on past data must use only what was known at the time, because using later revisions gives them an unfair advantage called look-ahead bias. This task rebuilds the data as it stood at a chosen past moment

## [ ] Task prompt

- Example: I'm backtesting our nowcast and need payrolls and housing starts exactly as they stood at 12:30 UTC on October 4, 2024, the moment the September jobs report came out. Attached is the release log our data team keeps, every release and revision. Which value was current for each month at that point?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the team's own release log columns and its rule for which release is current
    - Why bundle: Any forecaster or economist backtesting can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any series, cutoff and release log in this format
- Reasonable: No
  - Reason: Niche backtesting work that a public tool (ALFRED) already does; with the log attached it is a basic filter
- Why this specific skill: The current release depends on latest publication, then revision, then release id as text, and on the cutoff counting
- Could other common skills do it: No
  - Reason: The tie rules (a revision never beats a later publication, ids compared as text) exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the current release of each series and month the prompt asks for. The expected lines are computed by vintage.current from the case's log, with the cutoff typed into each verifier already converted to UTC (case 005 is 13:30Z for 8:30 in New York in December, which is right). The line format is stated in the skill
- Too vague, what it would miss: Not too vague; every line with release id and value is compared exactly and in order
- Corner cases: Timestamps are compared as strings (vintage.py:34), which works only because every log uses the same YYYY-MM-DDTHH:MM:SSZ form. Case 004's duplicate rows have ids 10000-10002 against R34-R36, so the text comparison of ids decides, which the skill states. The none answer is not tested

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: no: merging #83 conflicts with the staff drop of catalog-every-source (staff commit c6c2e1943 deleted tasks/catalog-every-source; #83, which carries #97, modifies its verifiers: modify/delete conflicts in verifiers/listing.py, sources.py and verifier_001-005.py). Resolving would mean choosing between the staff drop and the student content, so the merge was aborted. #83 also carries #77 (am555's cases 006-010), the claude-onepass harness, a qwen/qwen3.7-flash entry in benchmark/run.py and benchmark/config.yaml, and reports/am555/ and reports/fs72/; none of it is on the branch
- What changed: use-cases/006-010.json added, each with a release_log.csv, verifiers/verifier_006-010.py added, each with the cutoff typed as a UTC timestamp and the series list, EXPECTED from vintage.answer on the case's log. 006 is Bank of England / UK series at noon London time (Aug 1 2024), 007 work stoppages and job openings, 008 expects none, 009 payrolls and average hourly earnings at 8:30 New York on Mar 8 2024, 010 payrolls at 12:30 UTC Nov 1 2024. Skill and vintage.py unchanged
- Review points it touches: Decision (Drop: niche backtesting, ALFRED does it, a basic filter): not addressed; the cases are of the same kind. Verifier, Corner cases: the review notes the none answer is not tested; case 008 expects none. The string comparison of timestamps is unchanged
- Your update:

### PR #77 (tonylexfi, am555): tonylexfi tasks: use cases 006–010 for five tasks (am555)

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): London summer time, New York daylight and standard time, a release stamped exactly at the cutoff, zero readings, release ids compared as text, nothing current, a later release with a lower revision; each verifier types its cutoff in UTC; skill and solver unchanged
- Review points it touches: Decision (drop: niche backtesting work, a basic filter of the attached release log): not addressed; the new prompts still attach release_log.csv. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:
