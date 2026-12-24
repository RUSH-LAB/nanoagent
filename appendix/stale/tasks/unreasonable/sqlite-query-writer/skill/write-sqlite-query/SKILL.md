---
name: write-sqlite-query
description: Write a read-only SQLite SELECT query against the bookstore's database that returns exactly the rows a person describes, in the order they ask for.
---

# Write a query for the bookstore database

## The database

The bookstore's SQLite database has four tables:

- `authors` (id, name, country)
- `books` (id, title, author_id, price, published_year, stock)
- `customers` (id, name, email, country)
- `orders` (id, customer_id, order_date, total_amount, status); an order's number is its id

Open it and look at the data before writing: values are stored as they appear there (country `USA`, status `pending`, dates `YYYY-MM-DD`).

## Writing the query

- One `SELECT` on one table; never change the database.
- Select the columns asked for, in the order asked.
- Read the words exactly: "at least" / "or more" is `>=`, "more than" is `>`, "fewer than" is `<`.
- "Has X in its title" matches X anywhere, whatever its capitalisation (`LIKE '%x%'`, which in SQLite ignores case for ASCII letters).
- A value that is missing is `NULL`: "no email" is `email IS NULL`. A missing value matches no comparison, so `country != 'USA'` leaves out authors whose country is unknown, as the person means.
- "Each only once" is `SELECT DISTINCT`.
- Sort as asked, with every tie-break the person gives, and add `LIMIT` when they want only the first few.

## Output format

End your reply with `<answer>`, then the query, then `</answer>`, each on a line of its own (the query may span several lines). For example:

```
<answer>
SELECT "name" FROM "authors" WHERE "country" = 'UK' ORDER BY "name" ASC
</answer>
```
