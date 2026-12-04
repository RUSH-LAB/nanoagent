---
name: transpose-chart
description: Transposes a chord chart by a given interval of letter steps and semitones, moving each root and slash bass. Use it when given a chord progression and a target key.
---

# Transpose chart

## Goal
Transpose a chord chart into the target key, which is of the same mode as the source. Every note must be raised by the interval given (letter steps and semitones); the letter steps fix each new letter, and the accidental is whatever makes the pitch right.

## Input
The data is provided in your message. It includes the source key, the target key, an interval (a number of letter steps and a number of semitones), and the chart itself: a list of bars, each bar containing one or more chord symbols. You may use a shell or Python to compute the result.

## Transposition rule
For each chord symbol:
- Identify its root note (a letter, possibly with a `#` or `b`).
- If the chord has a slash (e.g., `X/Y`), the note after the slash is the bass and must be moved by the same interval.
- Move the letter up the alphabet `C D E F G A B`, wrapping from `B` to `C`, by the given number of letter steps.
- Adjust the accidental (none, `#`, or `b`) so the resulting pitch equals the original pitch raised by the given number of semitones (mod 12).
- Use natural pitches: `C` 0, `D` 2, `E` 4, `F` 5, `G` 7, `A` 9, `B` 11. A `#` adds 1, a `b` subtracts 1.

## Double accidentals
If the moved note would need `##` or `bb`, respell the same pitch one letter over:
- A double sharp moves to the next letter up. Examples: `F##` is `G`, `E##` is `F#`, `A##` is `B`.
- A double flat moves to the next letter down. Examples: `Bbb` is `A`, `Cbb` is `Bb`, `Fbb` is `Eb`.
Never output `##` or `bb`.

## What stays unchanged
- The chord suffix (everything between the root and the slash) is copied exactly. This includes symbols like `m`, `7`, `maj7`, `m7b5`, `sus4`, `add9`, `7#11`, `7b9`, `13`, `aug`, `dim7`, and so on. The `#` or `b` inside such suffixes (e.g., in `7#11` or `7b9`) is part of the chord, not a note, and never changes.
- The number of bars and the number of chords in each bar must match the original chart exactly.
- The order of bars and chords is preserved.

## Procedure
1. Read the given interval and chart from the message.
2. For each chord, apply the transposition rule to the root and to the bass after a slash (if any).
3. Respell any double accidentals as described.
4. Keep all suffixes and structure as-is.
5. Produce the transposed chart, with the target key as given, and each bar's chords in the same order.

Keep your reasoning short: one line per bar, each chord shown as `old -> new`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "to_key": "<one of C, G, D, A, E, B, F#, C#, F, Bb, Eb, Ab, Db, Gb, Cb, Am, Em, Bm, F#m, C#m, G#m, D#m, A#m, Dm, Gm, Cm, Fm, Bbm, Ebm, Abm>",
  "bars": [
    {
      "chords": [
        "<string>"
      ]
    }
  ]
}
```

Its fields:

- `to_key` (one of `C`, `G`, `D`, `A`, `E`, `B`, `F#`, `C#`, `F`, `Bb`, `Eb`, `Ab`, `Db`, `Gb`, `Cb`, `Am`, `Em`, `Bm`, `F#m`, `C#m`, `G#m`, `D#m`, `A#m`, `Dm`, `Gm`, `Cm`, `Fm`, `Bbm`, `Ebm`, `Abm`): The key transposed into, as the task gives it
- `bars` (list): The transposed chart
  - `chords` (list): The bar's chord symbols, in order, e.g. ["Bbmaj7", "F/A"]
