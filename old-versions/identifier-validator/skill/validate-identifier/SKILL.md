---
name: validate-identifier
description: Validates an IBAN or ISBN-13 identifier and reports a complete validation record. Use when asked to check either kind of identifier.
---

# Validate identifier

## Job
Given one identifier of a known kind (either an IBAN or an ISBN‑13), determine whether it is formally valid according to the standard rules, and produce a full machine‑checkable record of the outcome. Do not repair, guess, or complete the identifier; apply only the deterministic rules described below and report exactly what they yield.

## Normalization
1. Remove every ASCII space character from the raw identifier.
2. Convert all letters to uppercase.
3. For an ISBN‑13, also remove every ASCII hyphen.

If after these steps no characters remain, the identifier is rejected with reason `empty`.

## Validation rules

### IBAN
- After normalization, the text must match the pattern `[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}`.
- The first two letters must be a country code present in the official IBAN registry. That registry also specifies the allowed total length for each country; the normalized length must equal the registry value for that country.
- If the pattern fails, reject with `invalid-characters` (if unexpected characters) or `bad-format` (if the overall shape is wrong but characters are allowed). If the country code is absent from the registry, reject with `bad-country`. If the length does not match the registry, reject with `bad-length`.
- Then verify the embedded check digits (the two digits following the country code) against a computed value.

### ISBN‑13
- After normalization, the text must be exactly 13 digits.
- The first three digits must be either `978` or `979` (the ISBN prefix).
- If the length is not exactly 13, reject with `bad-format`. If non‑digit characters appear, reject with `invalid-characters`. If the prefix is wrong, reject with `bad-format` (or `bad-length` if length is wrong, but prefix is not length). The given precedence: `invalid-characters` if any non‑digit appears; `bad-format` if the shape or length fails; `bad-prefix` is not used – instead `bad-format` covers it.

## Check‑digit computation

### IBAN
1. Take the original normalized string (e.g. `CCDD...` where `CC` is the country code, `DD` the check digits).
2. Move the first four characters to the end: `BBAN + country_code + "00"` where `BBAN` is the rest after the first four.
3. Replace each letter with its two‑digit numeric value: A=10, B=11, … Z=35.
4. Compute the integer modulo 97.
5. The correct check digits are `(98 – mod97) ` formatted as two digits (with a leading zero if needed).
6. The identifier is valid only if the original check digits (the two digits after the country code) equal the computed value **and** the full normalized number’s modulo‑97 check passes: `mod97( BBAN + country_code + original_check_digits ) == 1`.

### ISBN‑13
1. Take the first twelve digits.
2. Multiply each digit by a weight alternating 1, 3, 1, 3, … starting with 1 on the first digit.
3. Sum these products.
4. Compute `(10 – (sum % 10)) % 10`; that is the correct check digit.
5. Compare with the thirteenth digit; if they differ, the identifier is invalid.

## Decision and reason
- The identifier is `valid` only when no validation step rejects it. In that case the reason is `null`.
- Otherwise the reason is the first applicable error in this order:
  - `empty` – no significant characters after normalization.
  - `invalid-characters` – characters not allowed in the family (e.g. letters in an ISBN‑13, or symbols not in `[A-Z0-9]` for IBAN).
  - `bad-format` – overall structure does not match the required pattern (e.g. wrong length, wrong prefix, insufficient length).
  - `bad-country` – IBAN country code not in the registry.
  - `bad-length` – IBAN length not consistent with the registry for that country.
  - `check-digit-mismatch` – the embedded check digits differ from the computed ones.
- Only one reason is reported, the first one encountered in the order above.

## Output record
The report must include:
- The kind of identifier (exactly `iban` or `isbn13`).
- The normalized text (uppercased, separators removed). If the input had no significant characters, this is an empty string.
- A boolean `valid` equal to `true` iff the reason is `null`.
- The reason code as listed above, or `null` when valid.
- Family‑specific details (only for the kind being validated, the other family’s fields are `null`):

For an **IBAN**:
- The two‑letter country code.
- The two check digits as they appear in the identifier.
- The BBAN (the remainder after the country code and check digits).
- The computed check digits (the ones that would make the IBAN correctly checksummed).

For an **ISBN‑13**:
- The three‑digit prefix (`978` or `979`).
- The first twelve digits (prefix plus the following nine digits, i.e. the body without check digit).
- The thirteenth digit as it appears in the identifier.
- The computed check digit.

Report these values exactly as they are, without any formatting beyond the raw strings. Do not round, truncate, or infer missing parts.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "kind": "<string>",
  "normalized": "<identifier after removing ignored separators and uppercasing. Empty string when the input had no significant characters>",
  "valid": <true or false: true if and only if reason is None>,
  "reason": <text or null: string>,
  "country_code": <text or null: iBAN only>,
  "check_digits": <text or null: iBAN only>,
  "bban": <text or null: iBAN only>,
  "computed_check": <text or null: the check characters the identifier ought to carry. IBAN>,
  "isbn_prefix": <text or null: iSBN-13 only>,
  "isbn_body": <text or null: iSBN-13 only>,
  "isbn_check_digit": <text or null: iSBN-13 only>
}
```

Its fields:

- `kind` (text)
- `normalized` (text): Identifier after removing ignored separators and uppercasing. Empty string when the input had no significant characters
- `valid` (true or false): True if and only if reason is None
- `reason` (text or null)
- `country_code` (text or null): IBAN only
- `check_digits` (text or null): IBAN only
- `bban` (text or null): IBAN only
- `computed_check` (text or null): The check characters the identifier ought to carry. IBAN
- `isbn_prefix` (text or null): ISBN-13 only
- `isbn_body` (text or null): ISBN-13 only
- `isbn_check_digit` (text or null): ISBN-13 only
