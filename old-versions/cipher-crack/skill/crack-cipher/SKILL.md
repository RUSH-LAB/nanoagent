---
name: crack-cipher
description: Finds the Caesar shift key and deciphers an encrypted message. Use it when given a ciphertext and asked what it says.
---

# Crack cipher

## Goal

Read an encrypted message by finding the one letter that shifts it back to English.

## Cipher rules

- Every letter was shifted forward by a fixed amount over the 26 uppercase letters, wrapping from Z to A.
- The key is one uppercase letter: A shifts by 0, B by 1, C by 2, and so on up to Z for 25.
- Spaces were left alone and are not shifted.

## How to solve

1. For each possible key letter from A to Z, shift every ciphertext letter backward by that key's amount (or forward by 26 minus that amount). Leave spaces as spaces.
2. Exactly one key produces a message that reads as English; all other keys produce nonsense.
3. Pick that key and copy its resulting message character for character.

## Submission rules

- Report the case identifier exactly as it appears in the task message.
- Report the key as one uppercase letter from A to Z.
- Report the message exactly as it reads under that key: uppercase letters and spaces, with no extra characters.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of postcard, dispatch, ledger, telegram>",
  "key": "<the key letter, A to Z>",
  "plaintext": "<the message the key turns the ciphertext into, uppercase letters and spaces>"
}
```

Its fields:

- `case` (one of `postcard`, `dispatch`, `ledger`, `telegram`): The case the message belongs to, as the task gave it
- `key` (text): The key letter, A to Z
- `plaintext` (text): The message the key turns the ciphertext into, uppercase letters and spaces
