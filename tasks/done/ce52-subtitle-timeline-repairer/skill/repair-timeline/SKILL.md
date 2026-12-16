---
name: repair-timeline
description: Re-time an SRT subtitle file for a video - shift every cue, clip to the video length, keep a minimum gap between cues and drop cues that no longer fit.
---

# Repairing a subtitle timeline

You get an SRT subtitle file and, from the request, how far to shift it (later or earlier, zero when the timing is already right), the video's length and the minimum gap wanted between consecutive cues (zero when none is asked for). Work in whole milliseconds: never round. When the video is a cut from a longer one, the shift moves the cut's start to zero and the video's length is the cut's length.

Go through the cues in the order they appear in the file. Never sort them, even if one is out of order.

1. Add the shift to the cue's start and end.
2. Clip both to the video: below 0 becomes 0, past the video length becomes the video length.
3. If a cue has already been kept, the start must be at least that kept cue's end plus the gap; if it is earlier, push the start to exactly that time. Do not clip again after this push. Never change the end.
4. Keep the cue if its start is now strictly before its end; otherwise drop it (a cue whose start equals its end is dropped).
5. Only a kept cue counts as "the previous cue" for step 3: a dropped cue changes nothing. The first kept cue needs no gap before it.

The text of each cue is kept exactly as it was.

## Output format

Save the kept cues as `fixed.srt` in the working folder, in order, renumbered 1, 2, 3, ...; each cue is its number, the line `HH:MM:SS,mmm --> HH:MM:SS,mmm`, its text, and a blank line. If no cue is kept, `fixed.srt` is an empty file.

Then end your reply with `<answer>`, one line listing the dropped cues by their original numbers in file order, and `</answer>`, each on a line of its own:

```
<answer>
Dropped: 2, 5
</answer>
```

or `Dropped: none` when every cue was kept.
