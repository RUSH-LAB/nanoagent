# [ ] sql-query-repair

**Decision: Drop. Fixing a broken SQL report query is a general coding exercise (wrong join, double counting, a missing filter) any model does without the skill, the skill only lists common SQL mistakes, and it is developer or data-analyst work on a made-up database**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, sql reporting

Skill summary: It fixes a broken read-only report query against a database so that it returns exactly what the report should, and confirms this by running it

Background (non-technical general description): Reports in businesses are often produced by database queries written in SQL, and these queries sometimes silently return wrong results, for example from a bad join or a missing filter. Analysts and developers who inherit such a report have to find the faults and fix the query, checking it against the actual data

## [ ] Task prompt

- Example: The revenue-by-region report has been showing nonsense since someone touched it last week. I've attached the query and a copy of the database. It should give paid revenue per customer region, in cents, counting each payment once, and leave out regions with no payments at all. Columns region and total_cents. Can you fix the query?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who maintains report queries on a SQLite database can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any broken report query, not just these two reports
- Reasonable: No
  - Reason: A general SQL debugging exercise on a made-up database
- Why this specific skill: The skill sets the working steps and the checks, such as running the query and not trusting the copy's rows
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It runs the repaired query read-only on four fixture databases built in repair.py and compares columns and rows with what the report should show, which repair.py computes from the fixtures. Row order is ignored and the aliases are required, as the skill states. The fixtures cover the double counting, the outer join and the October 1 boundary
- Too vague, what it would miss: Not too vague on the cases' faults; it compares the column names and the exact rows on four databases, so a query that fits only the attached copy fails
- Corner cases: A correct query that starts with WITH is rejected, because problem() requires the text to start with SELECT, though the skill only says one read-only SELECT statement. The fixtures have no NULLs or empty regions beyond a single case

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #85 (JamesVescovo24, jv88): jv88: extend and validate five tasks with cases 006–010

- Merged: yes (the merge keeps staff's removal of dependency-ordering)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) with their SQLite databases and queries; SKILL.md changes; the solver verifiers/repair.py now also tests each case's own databases and accepts queries that begin with WITH; new verifiers/reports.py computes 006–010's right rows; verifier_001–005 are rewritten for the new solver
- Review points it touches: Decision (drop: a general SQL-fixing exercise on a made-up database): not addressed. Verifier: cases 001–005's verifiers change, and WITH queries are now accepted; the 10-case check passes on the merged branch
- Your update:
