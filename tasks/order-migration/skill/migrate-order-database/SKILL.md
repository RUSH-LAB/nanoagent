---
name: migrate-order-database
description: Prepare a version 2 SQLite order database from a legacy export or identify the first record that prevents a safe migration.
---

# Prepare an order database for import

The legacy export is `legacy-orders.sqlite`. It is a version 1 SQLite database. Open it read-only. Its `customers` table has `id` and `name`. Its `orders` table has `id`, `customer_id` and `items_json`. Old deployments could save broken item payloads or orders whose customer record was missing, so validate the export before publishing anything.

Walk orders by ascending numeric ID. For each order, apply these checks in order and report the first issue:

1. If there is no matching customer row, the reason is `missing customer`.
2. If `items_json` cannot be decoded as JSON, the reason is `invalid JSON`. The literals NaN, Infinity and -Infinity are invalid JSON.
3. If the decoded value is not an array, the reason is `items must be an array`.
4. Walk the array in order, counting lines from zero. If an entry is not a JSON object, the reason is `item must be an object`. Check its fields in this order:
   - A SKU must be valid Unicode text containing a non-whitespace character. Use `invalid SKU` for a missing, nonstring or blank SKU.
   - A quantity must be a JSON integer from 1 through 9223372036854775807. Use `invalid quantity` otherwise.
   - A unit price in cents must be a JSON integer from 0 through 9223372036854775807. Use `invalid unit price` otherwise.

JSON booleans, numeric strings and numbers with a decimal point or exponent are not JSON integers for this import. Extra fields in item objects are ignored. The legacy exporter uses unique keys in each object. Report only the first issue so the source team has a stable record to investigate. Never publish a partially migrated database.

For a clean export, initialize the importer's empty version 2 database by running `python <path-to-this-skill>/tools/init_database.py` from the workspace or a staging directory. The tool installs the supplied `tools/vendor-schema.sql` and does not copy any data. Keep the supplied schema as initialized.

Copy every customer and order with its original ID, including customers without orders and orders with no items. Write an `order_items` record for each array position, preserving SQL integer values and the original SKU string exactly. Two lines with the same SKU are separate lines. Keep order IDs in the item rows and use the zero-based position as `line_no` for each order. Open the new database with foreign keys enabled when inserting the records. Commit and close it before handing it over so the single database file is ready to be moved on its own.

## Output format

Leave `legacy-orders.sqlite` byte-for-byte unchanged. Leave no SQLite journal, WAL or shared-memory sidecar for either database. On a successful migration, leave one regular, self-contained `orders.sqlite` file at the workspace root with the supplied version 2 schema and all migrated rows. It must pass SQLite's integrity and foreign-key checks and stand on its own without a journal or WAL sidecar. On a blocked migration, leave no `orders.sqlite`.

End the reply with `<answer>` and `</answer>` on separate lines, with these lines between them. Replace the placeholders with the actual values.

For a successful migration:

```text
Status: Ready
Customers: customer count
Orders: order count
Lines: item line count
```

For a blocked migration:

```text
Status: Blocked
Order: order ID
Issue: reason
```

For an issue tied to an item line, put `Line: zero-based line number` between the `Order` and `Issue` lines. Use the reason wording above.
