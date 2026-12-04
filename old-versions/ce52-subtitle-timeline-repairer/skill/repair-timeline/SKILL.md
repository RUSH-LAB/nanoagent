---
name: repair-timeline
description: Re-time an SRT subtitle file for a video - shift every cue, clip to the video length, keep a minimum gap between cues and drop cues that no longer fit.
---

# Repairing a subtitle timeline

You get subtitle cues (usually an SRT file), a shift in milliseconds (positive = later, negative = earlier), the video's length and the minimum gap wanted between consecutive cues. Everything is whole milliseconds: never round.

Go through the cues in the order they appear in the file (do not sort them, even if they are out of order):

1. Add the shift to the cue's start and end.
2. Clip both to the video: below 0 becomes 0, past the video length becomes the video length.
3. If a cue has already been kept, the start must be at least that kept cue's end plus the gap; if it is earlier, push the start to exactly that time. Do not clip again after this push. Never change the end.
4. Keep the cue if its start is now strictly before its end; otherwise drop it (a cue with start equal to end is dropped).
5. Only a kept cue counts as "the previous cue" for step 3: a dropped cue changes nothing. The first kept cue needs no gap before it.

The text of each cue is kept exactly as it was.

## The result

Save the kept cues as `fixed.srt` in the working folder, in order, renumbered 1, 2, 3, ...; each cue is its number, the line `HH:MM:SS,mmm --> HH:MM:SS,mmm`, its text, and a blank line. If no cue is kept, `fixed.srt` is an empty file.

Then end your reply with one line listing the dropped cues by their original numbers, in file order:

```
Dropped: 2, 5
```

or `Dropped: none` when every cue was kept.
