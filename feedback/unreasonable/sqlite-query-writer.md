# [ ] sqlite-query-writer

**Decision: Drop. Textbook SQL homework (one SELECT on one table with a filter and a sort) any model writes without the skill, which only restates SQL basics; developer work on a made-up bookstore database**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, bookstore database

Skill summary: It writes a read-only query against a bookstore's database that returns exactly the rows a person describes, in the order they ask for

Background (non-technical general description): SQL is the standard language for asking questions of a database, and SQLite is a small, widely used database that stores everything in a single file. A bookstore analyst or developer would write queries against tables of books, authors, customers and orders to answer business questions

## [ ] Task prompt

- Example: I need a query for our shop database: the title, price and stock of every book with "guide" in its title that costs $15.50 or more and has fewer than 100 copies in stock. Cheapest first, ties alphabetically by title, and only the first 5.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It is written for this bookstore's four tables and the way its values are stored (country USA, status pending, dates YYYY-MM-DD)
    - Why bundle: Anyone at the shop who needs a report from the database can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about the bookstore database
- Reasonable: No
  - Reason: Textbook SQL homework on a made-up database
- Why this specific skill: The table layout and the rules for reading words like "at least" and "no email" are the skill's
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It runs the agent's query read-only on the case's database and compares the rows with the rows of the expected query, which a copied solver (write_sql_query.py) builds from a spec I read in the verifier file. The order is compared only when the prompt asks for one. The skill's "one SELECT on one table" is not enforced
- Too vague, what it would miss: It compares result rows on the one attached database, so a query that hardcodes the ids or titles, or uses a join or a subquery, would pass if the rows match. Column names are not compared
- Corner cases: A query written for the wrong meaning that happens to give the same rows on this data is accepted. Rows with equal sort keys (same price and title in case 001) could come out in a different order and be rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (one-table queries on the bookstore database: stock over 100, out of stock before 2015, German customers with an email, customers with a shipped order over $160, cancelled orders of at least $75; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (drop: textbook SQL homework on a made-up database): not addressed.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
