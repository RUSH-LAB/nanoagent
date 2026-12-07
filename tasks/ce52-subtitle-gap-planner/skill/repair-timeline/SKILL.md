---
name: repair-timeline
description: Re-time an SRT subtitle file, shifting it into sync, cutting it to the video's length and keeping a minimum gap between subtitles.
---

# Repair a subtitle timeline

The person gives an `.srt` file, how far off it is, the video's length and the smallest gap their player allows between one subtitle and the next. Work in whole milliseconds throughout.

## Reading the file

An SRT file is a series of cues separated by blank lines. Each cue is its number, a line `HH:MM:SS,mmm --> HH:MM:SS,mmm` (start and end) and one or more lines of text. A cue's number is its position in the file, counting from 1.

## Repairing

1. **Shift** every start and end by the same amount. Subtitles that come too late move earlier (subtract the delay); subtitles that come too early move later (add it).
2. **Cut to the video**: any shifted time below 0 becomes 0, and any time past the video's length becomes the length.
3. **Space the cues**, going through them in the file's order, never sorted by time, even when a cue is out of order:
   - The first cue kept has no gap before it: its start stays as it is.
   - For every later cue, its start becomes the later of its own start and the end of the last cue kept plus the gap. Its end never changes.
   - Keep the cue only if its start is now strictly before its end. Otherwise drop it. A dropped cue does not count as the last cue kept, so the next cue is spaced from the cue kept before it.

Text, including its line breaks, is copied exactly.

## Output format

Leave the original file as it is and save the repaired subtitles next to it under the same name with `.fixed` before `.srt` (`episode.srt` becomes `episode.fixed.srt`). It holds the kept cues in the original order, numbered again from 1, each as its number, its `HH:MM:SS,mmm --> HH:MM:SS,mmm` line and its text, with one blank line between cues.

End your reply with `<answer>`, then `Dropped: ` and the original numbers of the dropped cues in file order, separated by `, ` (or `Dropped: none`), then `</answer>`, each on a line of its own.
