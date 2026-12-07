---
name: crack-cipher
description: Find the key of a Caesar-shifted message and read what it says. Use when someone pastes a shifted ciphertext and asks what it means.
---

# Cracking a shift cipher

A Caesar (shift) cipher moves every letter of a message forward by the same number of places in the alphabet, wrapping from Z back to A. Only the letters A to Z move: spaces, digits and punctuation stay exactly as they are, so word lengths and numbers survive.

## The key

The key is the letter that says how far each letter was moved forward when the message was **enciphered**: A moves it 0 places, B 1, C 2, and so on to Z, 25. So a message enciphered with key H turns THE into AOL, and you get it back by moving every letter of the ciphertext 7 places backward. Give the key in this enciphering sense, never the number of places you moved back.

## How to crack it

1. Read the ciphertext in uppercase letters.
2. For each key from A to Z, move every letter of the ciphertext backward by the key's number of places, wrapping from A to Z, and leave every other character alone.
3. Exactly one key gives English; the other 25 give nonsense. Pick it.

A few lines of Python are the quickest way to print all 26 readings.

## Output format

Say briefly how you found the key, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly two lines:

```
<answer>
Key: H
Message: MEET ME BY THE OLD MILL
</answer>
```

`Key:` the key letter, uppercase. `Message:` the deciphered message in uppercase, character for character as the key gives it, with its spaces, digits and punctuation where the ciphertext has them.
