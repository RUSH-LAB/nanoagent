---
name: write-sql-query
description: Converts a structured query specification into an exact parameterized SQLite SELECT statement. Use when given query requirements and asked for SQL.
---

# Write sql query

## Goal
- Convert the described query into one SQLite SELECT statement that is exact and independently verifiable.
- Use only the fixed schema supplied with the case.
- Select exactly one table per query.

## SQL text construction
- Begin with `SELECT `, or `SELECT DISTINCT ` when duplicate rows must be removed.
- List the requested columns in the order requested, each double-quoted, separated by a comma and one space (`, `). When all columns are requested, the list is exactly `*`, written double-quoted like any column.
- Add ` FROM ` followed by the double-quoted table name.
- Do not add aliases, semicolons, or any other SQL text.

## Filtering
- If restrictions are specified, append ` WHERE ` and join them with ` AND `.
- Keep the conditions in the order requested. For each condition that compares a column to a supplied value, write the double-quoted column, one space, the operator, one space and a `?` placeholder; add that value to the parameter list in the same order.
- For null checks, write the double-quoted column, one space and `IS NULL` or `IS NOT NULL`; these add no placeholder and no parameter.
- The operators are exactly `=`, `!=`, `>`, `>=`, `<`, `<=`, `LIKE`, `IS NULL` and `IS NOT NULL`, written as here; do not generate arbitrary conditions.

## Ordering and limit
- If an order is requested, append ` ORDER BY ` and join the entries, in the order requested, with `, `; each entry is the double-quoted column, one space and `ASC` or `DESC`.
- If a maximum number of rows is requested, append ` LIMIT ?` and append that number as the last parameter.

## Parameters
- Keep all values out of the SQL text; use placeholders.
- Each parameter keeps its value's type: a number is a JSON number (a whole number as an integer, a decimal as a decimal), text is a JSON string without the quotes that surround it in the request, and LIKE patterns keep their `%` and `_` wildcards as given.
- Parameter values appear in the order their placeholder conditions appear in the `WHERE` clause.
- If a limit is present, its parameter comes after all filter parameters.

## Validity
- The input is guaranteed valid, so every case has an answer. Do not mutate the database or produce anything other than a SELECT statement.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "sql": "<the generated parameterized SQLite SELECT statement>",
  "parameters": [
    "<a string or a number: one placeholder's value>"
  ],
  "table": "<the selected table>",
  "columns": [
    "<string>"
  ]
}
```

Its fields:

- `sql` (text): The generated parameterized SQLite SELECT statement
- `parameters` (list): Parameter values in SQL placeholder order (str, int, or float)
- `table` (text): The selected table's name, as in the schema
- `columns` (list): The selected columns, as listed in the SQL, unquoted
