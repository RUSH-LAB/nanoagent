---
name: map-columns
description: Maps each column of a messy customer export to the correct standard field. Use it when asked to classify customer data from headers and samples.
---

# Map columns

## Goal
Determine which target field each column of a given customer export holds, using its column header and sample values together.

## Target fields
A column can be assigned one of: customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, or unmapped.

Definitions:
- `birth_date` is a date of birth.
- `signup_date` is the day the customer's account was opened.
- `lifetime_value` is the total money the customer has spent.
- `full_name` holds given name and surname together in one value.

## Mapping rules
- Use the header and the sample values together as evidence. Headers may be abbreviated, in German, Spanish, or French, vendor-specific, or opaque (like a generated field name). A vague header (such as "Code", "Cd", "Nr.", "Datum", "Name") can be any field of its kind; let the sample values decide.
- Use each target field for at most one column.
- Assign `unmapped` to a column that fits no target field. This includes internal references, promo codes, categories, flags, notes, and any column whose header names something that is not a target field (for example a last-login date or a credit limit), even if its values look like a target field's.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": <a whole number: the case number, as given>,
  "col01": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col02": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col03": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col04": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col05": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col06": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col07": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col08": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col09": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>",
  "col10": "<one of customer_id, full_name, first_name, last_name, email, phone, birth_date, street, city, state, postal_code, country, signup_date, lifetime_value, unmapped>"
}
```

Its fields:

- `case` (whole number): The case number, as given
- `col01` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col02` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col03` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col04` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col05` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col06` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col07` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col08` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col09` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
- `col10` (one of `customer_id`, `full_name`, `first_name`, `last_name`, `email`, `phone`, `birth_date`, `street`, `city`, `state`, `postal_code`, `country`, `signup_date`, `lifetime_value`, `unmapped`): The target field this column holds, or unmapped when it fits none
