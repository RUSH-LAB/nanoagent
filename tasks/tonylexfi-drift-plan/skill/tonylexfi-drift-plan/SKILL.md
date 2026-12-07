---
name: tonylexfi-drift-plan
description: Plan what to do with each field when a new data batch has drifted from its table's schema, from the schema and the batch file.
---

# Planning for schema drift

Someone has a table and a new batch to load into it, and wants to know, field by field, whether to keep the field as it is, add it, widen it, or hold it back. This is only a plan: never change the table or the batch.

## Reading the inputs

**The table's schema** comes either as the person describes it or as the JSON `bq show --schema` prints: a list of fields, each with a `name`, a `type` and maybe a `mode`.

- Types: `INTEGER` or `INT64` is integer; `FLOAT`, `FLOAT64`, `NUMERIC` or `BIGNUMERIC` is number; `STRING` is string; `BOOLEAN` or `BOOL` is boolean.
- `REQUIRED` means nulls aren't allowed. `NULLABLE` allows them, and a field with no `mode` at all is `NULLABLE` too, since that's BigQuery's default.

**The batch** is a newline-delimited JSON file, one record per line. Profile every field that appears as a key in any record:

- The type of each non-null value: `true`/`false` is boolean, never an integer, and `0`/`1` are integers, never booleans. A number written with a decimal point or an exponent (`2.5`, `12.0`, `1e3`) is a number, even when its value is whole; one written without them is an integer. A quoted value is a string, even `"00412"`.
- The nulls: a record with the value `null` counts as a null, and so does a record that leaves the key out.
- A field that appears in no record at all is absent from the batch. A field that appears only with nulls is present, with no types seen.

## Deciding each field

Take every field in the schema or the batch.

**In the schema, absent from the batch:** if it's nullable, `retain`, `optional_absent`; if it's required, `quarantine`, `required_absent`.

**In the batch, not in the schema:**
- No types seen (only nulls): `quarantine`, `unknown_new_type`.
- A single type, or only integers and numbers: `add_nullable`, `new_field`.
- Any other mix: `quarantine`, `type_conflict`.

**In both**, in this order:
1. If the batch has any nulls and the field is required: `quarantine`, `null_violation`. This comes first, even when the types are wrong too.
2. The types allowed are the schema's own type, plus integer when the schema type is number. If every type seen is allowed (no types seen counts as allowed): `retain`, `compatible`.
3. If the schema type is integer and the types seen are numbers, or numbers and integers: `widen_number`, `numeric_widening`.
4. Anything else: `quarantine`, `type_conflict`.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: one line per field, sorted by field name (plain character order), as `<field>: <action>, <reason>`. For example:

```
<answer>
amount: retain, compatible
legacy_id: retain, optional_absent
price: widen_number, numeric_widening
</answer>
```
