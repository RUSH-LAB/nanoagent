---
name: repair-sql
description: Repairs a faulty read-only SQL query so it meets a business requirement on several SQLite test databases, and records its results. Use it when a query must be fixed and checked.
---

# Repair sql

## Job

You are given a database schema, a business requirement, a faulty query, the case's name and seed, and the rows of several labeled test databases. Write a repaired query that meets the requirement, run it on every test database, and record what it returns. You may use a shell and Python (its `sqlite3` module) as you like.

## The query

- One read-only `SELECT` statement: it starts with `SELECT` (any case, leading whitespace allowed) and is 1 to 3000 characters long.
- No semicolon, and no comment marker: no `--`, `/*` or `*/` anywhere in the text.
- It is judged by running it in SQLite on each test database built from the schema and the given rows. Its result must have exactly the column names the requirement asks for, in that order (name them with `AS` aliases), and exactly the right rows on every test database. Row order does not matter.
- It may return at most 500 rows.

## Results of one test database

For each test database, in the order given, record:

- `label`: the database's label, as given.
- `columns`: the result's column names, in order, as SQLite reports them (Python's `[d[0] for d in cursor.description]`).
- `rows`: each result row as the JSON text of a list of its values in column order, written by `json.dumps(list(row), ensure_ascii=False, separators=(',',':'))` (such as `["North",3]`), and the list of those texts sorted in plain character order (Python's `sorted()`). Keep duplicates. A query that returns no rows gives `[]`.

The results must be what your query actually returns.

## The report file

Write one report file in your working directory:

- Its content is the JSON object with the keys `case` (the case's name), `seed` (the seed, a whole number), `sql` (your query, exactly as in `answer.json`) and `results` (the list of results above, one object with `label`, `columns` and `rows` per test database), written as the UTF-8 bytes of `json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"`.
- Its digest is the lowercase hex SHA-256 of exactly those bytes.
- Its path is `reports/result-<digest>.json`, relative to your working directory.

Write the bytes once and do not change the file afterwards.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<the case's name, as given>",
  "seed": <a whole number: the seed, as given>,
  "sql": "<your repaired query, the same text as in the report>",
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<the report's lowercase hex SHA-256>",
  "results": [
    {
      "label": "<the test database's label>",
      "columns": [
        "<a column name>"
      ],
      "rows": [
        "<one row's JSON text>"
      ]
    }
  ]
}
```

Its fields:

- `case` (text): the case's name, as given
- `seed` (whole number): the seed, as given
- `sql` (text): the repaired query
- `path` (text): the report file's path
- `digest` (text): the report's SHA-256
- `results` (list): one entry per test database, in the order given, the same as the report's `results`
  - `label` (text)
  - `columns` (list): the result's column names, in order
  - `rows` (list): sorted JSON texts of each row in column order; duplicates retained
