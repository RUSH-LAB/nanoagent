---
name: map-customer-columns
description: Map each column of a messy customer export (CSV) to the customer record's standard fields, or mark it as not imported, from its header and its values together.
---

# Map a customer export's columns

## The customer record's fields

`customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`.

- `birth_date` is a date of birth; `signup_date` is the day the customer's account was opened.
- `lifetime_value` is the money the customer has spent in total.
- `full_name` holds given name and surname together in one value; `first_name` and `last_name` hold one of them.

## Reading a column

Use the header and the values together.

- Headers may be abbreviated, in German, Spanish or French, a vendor system's names, or say nothing (`fld_07`, `attr12`). Then the values decide.
- A vague header (`Code`, `Cd`, `Nr.`, `Datum`, `Name`, `Kontakt`) can be any field of its kind: the values decide which (a `Name` column of single given names is `first_name`).
- A header that names something that is not one of the fields means the column is not imported, even when its values look like a field's: a last-login date is not `signup_date`, a credit limit, loyalty points or an order count is not `lifetime_value`, an account manager, sales rep or company is not `full_name`, a batch reference or promo code is not `customer_id`.
- Categories, flags and notes fit no field either.

Each field is used for at most one column.

## Output format

End your reply with `<answer>`, then one line per column in the file's order, then `</answer>`, each on a line of its own. Each line is the header exactly as in the file, a colon, and the field, or `unmapped` for a column not imported:

```
<answer>
Kunden-Nr.: customer_id
Account Manager: unmapped
</answer>
```
