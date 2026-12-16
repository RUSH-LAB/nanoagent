# [ ] web-log-parser

**Decision: Drop. Same as the triage tasks: IT-only work that log tools (or one grep command) already do, counting a server error log's entries by kind, with the kinds being the author's own categories**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, server logs

Skill summary: It reads a web server's error log and counts the entries by kind of problem, optionally only within a given stretch of time

Background (non-technical general description): Nginx is a very popular web server, and it writes an error log recording problems it meets, such as refused connections, missing files or timeouts. System administrators read these logs to see what is going wrong with a website and how often. The task sorts log entries into a few kinds of problem and counts them

## [ ] Task prompt

- Example: Our shop site had a rough night. The nginx error log from the server is attached. Can you tell me what kinds of problems it shows and how many of each?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The six kinds of problem and the order in which they are tried (connection refused first, upstream last) are this skill's own classification
    - Why bundle: Anyone who runs nginx can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any nginx error log and any time window, not just this prompt
- Reasonable: No
  - Reason: IT-only log counting that tools already do
- Why this specific skill: The first-match order decides which kind a line with both "refused" and "upstream" gets, and only the skill states it
- Could other common skills do it: No
  - Reason: Other common skills would not know these six kinds or their order, so they would count the same lines differently (for example every "upstream" line as upstream)

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the count of each kind, as the prompt asks. The expected counts are computed by code (weblog.py) from the attached error.log with the line pattern and classifier from the skill, and the time window of the prompt. The six lines in order and the window rule (start included, end excluded) are in the skill. It also accepts extra spaces inside a line, which the skill does not mention
- Too vague, what it would miss: Not too vague; it compares all six lines exactly, kind and count
- Corner cases: None found; the logs are single-day and fixed-width, so comparing the time as text is right, and the entries at exactly 14:15:00 and 10:00:00 are handled as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (nginx error logs: a PHP upgrade, an API outage around a restart, a ticketing site on opening night with a time window, a clinic portal with few lines marked error, a maintenance window; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (drop: IT-only work log tools or grep already do, author's own categories): not addressed.
  - Verifier: 006 counts permission denied on a FastCGI socket as permission denied, not an upstream error.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
