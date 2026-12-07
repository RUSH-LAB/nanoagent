---
name: crack-message
description: Work out which classical cipher encoded a secret English message, find its key, and recover the exact original text.
---

# Cracking a secret message

Someone gives you a message in English that was encoded with a classical pen-and-paper cipher, without saying which one. Find the cipher and its key, decode the message, and say which cipher it was.

## What the encodings have in common

- Only letters are encoded, over the 26-letter alphabet A to Z, wrapping from Z back to A. Spaces, digits, punctuation and every other character stay exactly as they are.
- Case is kept: an uppercase code letter stands for an uppercase letter, a lowercase one for a lowercase letter.
- In any cipher that shifts letters by changing amounts, only letters move the cipher along: spaces, digits and punctuation are skipped, never counted.

## The ciphers

Numbering the letters a = 0, b = 1, ..., z = 25:

- **caesar**: every letter is shifted forward by the same amount.
- **atbash**: the alphabet is reversed: a becomes z, b becomes y, and so on.
- **affine**: letter x becomes (a × x + b) mod 26, for a multiplier a with no common factor with 26 and any b.
- **substitution**: every letter is replaced by its own fixed letter, with no formula behind the mapping.
- **vigenere**: the shift changes letter by letter following a short keyword (a = shift 0, b = shift 1, ...), repeating it.
- **progressive_shift**: the shift starts at some amount and grows by the same step with every letter, wrapping at 26.

Several of these overlap: a caesar shift is also an affine cipher (a = 1), a vigenere with a one-letter keyword and a progressive shift with step 0; atbash is also affine (a = 25, b = 25); every caesar, atbash and affine cipher is also a substitution; a progressive shift is also a vigenere with a 26-letter keyword. Always name the **most specific** cipher that produces the encoding: caesar or atbash before affine, affine before substitution, caesar before vigenere and progressive_shift, and progressive_shift before vigenere. So once you have cracked a letter-for-letter mapping, check whether a caesar, atbash or affine rule produces the whole mapping before calling it substitution; and once you have the shifts, check whether they are all equal or grow by a fixed step before calling it vigenere.

## How to work

Study the message: word lengths and patterns, repeated letters and words, letter frequencies (on every n-th letter, for a repeating key). Python in your shell is good for counting letters and trying keys. Short common words (the, and, a, I, of, to) and known shapes in the text (a date, coordinates, a signature) give the key away. Before you answer, encode your decoded text with the cipher and key you found and confirm it gives back the message exactly, letter for letter and case for case. The decoded text must be sensible English throughout.

## Output format

Say briefly how you worked out the cipher and its key, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly two lines: `Method: ` followed by the cipher's name exactly as written above (`caesar`, `atbash`, `affine`, `substitution`, `vigenere` or `progressive_shift`), then the decoded message on one line, every letter, space, digit and punctuation mark as in the original, in its original case. Do not correct or reword it. For example:

```
<answer>
Method: caesar
Meet me by the old oak at 7, and bring the map.
</answer>
```
