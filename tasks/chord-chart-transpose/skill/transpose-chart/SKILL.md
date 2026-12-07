---
name: transpose-chart
description: Transpose a band's bar chart of chord symbols into another key of the same mode, spelling every note the way the new key does.
---

# Transpose a chord chart

A bar chart is a text file: a title, a line `Key: <key>` (with maybe a tempo beside it), section names (`Verse`, `Chorus`, ...) and bar lines. A bar line starts with `|`; each bar between two `|` holds one or two chord symbols, or `%` (the same as the bar before). The person tells you the key they want, of the same mode as the chart's (major to major, minor to minor).

## Moving a chord

Every chord symbol is a root note, then a suffix, then maybe `/` and a bass note: in `F#m7b5/C`, the root is `F#`, the suffix `m7b5`, the bass `C`. A note is a letter `A` to `G` with maybe one `#` or `b`.

1. The interval is from the chart's key to the new key, both read by their tonic (the key name without its `m`): count the letters up the alphabet C D E F G A B (B wraps to C) and the semitones up (mod 12) from the old tonic to the new. From F to Eb that is 6 letters and 10 semitones; from Gm to Bm, 2 letters and 4 semitones.
2. Move the root, and the bass if there is one, by that interval: the new letter is the old letter moved up that many letters, always, and its accidental is whatever gives the old pitch moved up that many semitones: none, `#` or `b`. Natural pitches: C 0, D 2, E 4, F 5, G 7, A 9, B 11; `#` adds 1 and `b` takes 1. So notes like `E#`, `B#`, `Cb` and `Fb` are written as they come out, never as F, C, B or E. For example, from F to Eb, `Bb` becomes `Ab` and `D7b9` becomes `C7b9`; from Bb to F#, `A` becomes `E#`.
3. If a moved note would need `##` or `bb`, write the same pitch one letter over: a double sharp goes to the next letter up (`F##` is `G`, `E##` is `F#`), a double flat to the next letter down (`Bbb` is `A`, `Fbb` is `Eb`). Never write `##` or `bb`.
4. Copy the suffix exactly. A `b` or `#` inside it (`7b9`, `maj7#11`, `m7b5`) belongs to the chord, not to a note, and never moves.

## The new chart

Every line of the chart stays as it is, in its place, except that every chord in a bar line is moved, `%` stays `%`, and the key line names the new key, written the way the chart writes keys: the letter, then `#` or `b` if it has one, then `m` for a minor key (`F#`, `Bbm`, `Ab`), however the person words it ("F sharp" is `F#`, "B minor" is `Bm`, "B major" is `B`). The tempo stays.

## Output format

End your reply with `<answer>` on a line of its own, then the whole new chart, every line of it in order from the title to the last bar line (blank lines may be left out; the spacing inside a line is free), then `</answer>` on a line of its own.
