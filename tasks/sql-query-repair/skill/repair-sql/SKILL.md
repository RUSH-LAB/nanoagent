---
name: repair-sql
description: Fix a broken read-only SQL report query against a SQLite database so it returns exactly what the report should, and check it by running it.
---

# Repairing a report query

The person has a report query that returns the wrong thing, a copy of the SQLite database it runs on, and says what
the report should show and which columns it has. Fix the query.

## How to work

- Read the database's schema and the query, then find every way the query departs from what the report should
  show. Common faults: a join on the wrong key, an outer join that keeps rows the report must leave out, a filter
  that is missing or compares the wrong value (SQLite compares text case-sensitively), and joins that count a row
  more than once.
- Run your query on the copy (Python's `sqlite3` works) and check its rows against what the report should show,
  worked out by hand from the data.
- The query must be right for any data in this schema, not only for the copy: the report's rules, not the rows you
  see, decide it. It is checked on other databases with the same schema.

## The query

- One read-only `SELECT` statement.
- Exactly the columns the person names, in that order, named with `AS` aliases.
- Exactly the rows the report should have; row order does not matter.

## Output format

Explain briefly what was wrong, then end your reply with `<answer>` on a line of its own, the repaired query (one or
more lines, no code fence), then `</answer>` on a line of its own:

```
<answer>
SELECT c.name AS name, COUNT(*) AS orders
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.name
</answer>
```
