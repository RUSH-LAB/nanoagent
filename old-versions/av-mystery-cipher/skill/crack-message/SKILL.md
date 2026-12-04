---
name: crack-message
description: Solves an unknown classical cipher from an encoded English message and recovers the exact plaintext. Use when asked to decode a secret message.
---

# Crack message

## Goal

Decode the secret message. The message is English text encoded with an unknown classical cipher. Work out the cipher and its key by reasoning about the encoded text, then recover the exact original plaintext.

## Facts to use

- The encoding changes only letters. Spaces, punctuation, digits, and all other non-letter characters stay exactly as they appear.
- For any shifting cipher, non-letter characters do not advance the shift.
- Case is preserved: an uppercase encoded letter maps to an uppercase plaintext letter, and a lowercase encoded letter maps to a lowercase plaintext letter.
- The alphabet is the usual 26-letter English alphabet, A through Z, cycling around.
- The plaintext is normal, sensible English with ordinary capitalization and punctuation.

## Possible ciphers

The cipher is one of the classical kinds:

- Caesar shift: every letter is shifted by a fixed amount.
- Atbash: the alphabet is reversed so each letter maps to its opposite.
- Affine: each plaintext letter is replaced using a linear rule over the alphabet, with a multiplier that is coprime to 26.
- General substitution: each plaintext letter is replaced consistently by another letter, but not necessarily according to a simple formula.
- Vigenere: the shift repeats according to a short keyword.
- Progressive shift: the shift starts at some value and increases by a fixed step for each letter, cycling every 26 letters.
- Transposition: the letters are rearranged rather than replaced.
- If none of these fits, treat it as another cipher.

## How to solve it

- Start by writing out the encoded text and studying its patterns: word lengths, repeated words, repeated letter patterns, and letter frequencies.
- Test simple possibilities first, but do not assume the cipher is simple; let the text guide your reasoning.
- Use a shell or Python as you like to try transformations and score candidate outputs against English.
- For shifting ciphers, remember that spaces, punctuation, and digits are skipped when advancing the shift.
- For substitution ciphers, look for common short words, repeated patterns, and frequency clues.
- For transposition, check whether the set of letters is consistent with English and whether rearranging the letters produces ordinary words and phrases.
- Keep the exact case and all non-letter characters in your candidate plaintext from the start, so the final answer is exact.

## Before deciding

- The recovered plaintext must be coherent English and must make sense as a whole message, not just look like English-shaped fragments.
- Check that the proposed cipher and key transform the plaintext back into the exact encoded text, including case.
- Check that every letter in the encoded text is accounted for.
- If more than one method fits, report the most specific one. A letter mapping that a Caesar shift, Atbash or an affine rule produces is reported by that name (`caesar`, `atbash` or `affine`), never as `substitution`; use `substitution` only when no such rule produces the mapping.

## Final answer

- Report the cipher method and the recovered text exactly.
- Preserve case, spaces, digits, punctuation, and every other character.
- Do not paraphrase, translate, or “fix” the plaintext after recovering it; only the exact original sentence is correct.
- If you are not fully certain, give the best complete reconstruction you can rather than refusing or stopping; every case can be solved from the given message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "method": "<one of caesar, atbash, affine, substitution, vigenere, progressive_shift, transposition, other>",
  "plaintext": "<the original message, exactly>",
  "gave_up": <true or false: true only if you could not solve it>
}
```

Its fields:

- `method` (one of `caesar`, `atbash`, `affine`, `substitution`, `vigenere`, `progressive_shift`, `transposition`, `other`): How the message was encoded
- `plaintext` (text): The original message, exactly
- `gave_up` (true or false): True only if you could not solve it
