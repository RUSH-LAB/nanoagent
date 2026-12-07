---
name: reconstruct-file
description: Reassemble a file from the parts a broken or ranged download saved, finding missing and conflicting byte ranges, and save it only when every byte is known.
---

# Reassembling a file from download parts

A download that kept breaking, or that could only fetch small ranges, saved each range request's response as its own file named after the range it asked for: `bytes_<start>-<end>.part`, with `start` and `end` the first and last byte asked for, counted from 0. You are told the whole file's size in bytes and the name it should have. You rebuild it byte by byte and report what is missing or contradictory.

## Where each part's bytes go

- A part's bytes belong at its `start` offset: its first byte is file byte `start`, its second `start + 1`, and so on.
- A part covers only the bytes it actually holds. A response can come back short or empty, so a part may hold fewer bytes than its name asked for, or none: it covers nothing past its last byte. Never take the name's `end` as covered.
- Compare raw bytes, never text after decoding or line-ending conversion.

## Deciding each byte

For every byte position from 0 to size − 1, look at **every** part that covers it:

- no part covers it: the byte is **missing**;
- every part that covers it holds the same value: the byte is that value, however many parts agree;
- two parts covering it hold different values: the byte is **conflicting**. There is no first-wins, last-wins or majority rule: a third part agreeing with one side never settles it, and newer or larger parts are no more trusted than others.

Never fill a missing or conflicting byte with a guess, a zero or text that looks likely.

## The result

- A missing range is a run of consecutive missing bytes that cannot be extended on either side; a conflicting range likewise, for conflicting bytes.
- The status is `conflict` if any byte conflicts, even when some are also missing; otherwise `incomplete` if any byte is missing; otherwise `complete`.
- A file that is not complete is never saved, even if you are asked to save it, since part of it would be guessed.

## Output format

Only when the status is `complete`, save the rebuilt file in the working folder under the name you were given, holding exactly the rebuilt bytes. When it is not complete, save no file under that name. Leave the parts as they are in either case.

Explain briefly what you found, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly three lines: `Status: ` and the status (`complete`, `incomplete` or `conflict`), `Missing: ` and the missing ranges, and `Conflicting: ` and the conflicting ranges. Write a range as its first and last byte, inclusive, joined by a hyphen (`120-199`; a single byte is `4096-4096`), the ranges in increasing order separated by a comma and a space, or `none` when there are none. For example:

```
<answer>
Status: incomplete
Missing: 120-199, 7000-7311
Conflicting: none
</answer>
```
