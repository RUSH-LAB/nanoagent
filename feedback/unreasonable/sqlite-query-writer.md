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
