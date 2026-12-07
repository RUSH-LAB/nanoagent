---
name: validate-identifier
description: Check whether an IBAN or an ISBN-13 is valid, say why not, and give the check digits it should carry.
---

# Validating an IBAN or an ISBN-13

You are told (or can tell from the request) whether each identifier is an IBAN or an ISBN-13. Apply only the rules below: never repair, guess or complete an identifier.

## Normalising

Remove every space and uppercase every letter. For an ISBN-13, also remove every hyphen. Nothing else is removed: a hyphen in an IBAN, a dot, or a word such as "ISBN" stays and counts as a character.

## IBAN

Check in this order; the first failure is the reason.

1. Nothing left after normalising: `empty`.
2. Any character other than A–Z and 0–9: `invalid-characters`.
3. Not two letters, then two digits, then 11 to 30 letters or digits: `bad-format`.
4. The first two letters are not a country in `iban-lengths.csv` (beside this file): `bad-country`.
5. The total length is not that country's length: `bad-length`.
6. The check fails: `check-digit-mismatch`. Move the first four characters to the end, replace each letter by a number (A=10, B=11, … Z=35) and take the whole number modulo 97; it must be 1.

The check digits it should carry are worked out once the country is known (from step 5 on, even when the length is wrong): take everything after the first four characters, append the country code and `00`, replace letters as above, take the number modulo 97, and subtract it from 98; write the result as two digits (`05`, not `5`). Before step 5 there are none.

## ISBN-13

1. Nothing left after normalising: `empty`.
2. Anything other than digits: `invalid-characters`.
3. Not exactly 13 digits: `bad-length`.
4. The first three digits are not `978` or `979`: `bad-format`.
5. The 13th digit differs from the check digit it should carry: `check-digit-mismatch`.

The check digit it should carry is worked out whenever there are exactly 13 digits (from step 4 on, even with a wrong prefix): multiply the first twelve digits by 1, 3, 1, 3, … (1 on the first), add them up, and take (10 − sum mod 10) mod 10. Before that there is none.

An identifier is valid only when no step fails.

## Output format

For identifiers given in the message, explain briefly, then end your reply with `<answer>`, then four lines per identifier, then `</answer>`, each on a line of its own:

```
<answer>
Normalized: <the normalised text>
Valid: yes | no
Reason: <reason code, or none when valid>
Check: <the check digits it should carry, or none>
</answer>
```

For identifiers listed in a file, write `results.csv` in the working directory with exactly the header `normalized,valid,reason,check` and one row per identifier, in the file's order, with the same four values (`yes`/`no`, `none` for no reason or no check digits).
