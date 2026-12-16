# [ ] ce52-subtitle-timeline-repairer

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: file conversion, video subtitles

Difficulty: Easy
  - Reason: The job is mostly adding one fixed amount to every subtitle time, plus trimming to the video and keeping a gap between lines; any model can do it without the skill, and only the small rules for the gap and for removed lines can trip it up

Skill summary: When a video's subtitles show up too early or too late, it moves every subtitle by the right amount, cuts off any that fall outside the video, keeps a small gap between lines so they don't run into each other, and saves the fixed file

Background (non-technical general description): SRT is a very common plain-text subtitle format in which each subtitle line (cue) has a start and end time. When a video is trimmed, re-edited or comes from a different version, the subtitles drift out of sync and need to be shifted and tidied. This job falls to people who make or fix subtitles for videos

## [ ] Task prompt

- Example: The subs for the episode 3 clip show up about a second and a half too early, can you push them 1500 ms later? The clip is exactly 30 seconds long, and keep at least 100 ms between lines so they don't flash into each other.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who fixes subtitle timing can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any SRT file and any shift, video length and gap
- Reasonable: Yes
  - Reason: Subtitles often come out of sync after a cut or a shift, and players need a gap between cues
- Why this specific skill: It fixes one order for shifting, trimming to the video and spacing out lines, so every subtitle ends up at one exact time
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks fixed.srt and the dropped list the prompts ask for. The expected result is computed from the case's own srt by a solver (checks.py:expected through srt.py:expected) with the shift, length and gap that each prompt states (the cut from 0:45 in use case 004 gives minus 45000 and 40000). The file and the Dropped line are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every cue's start, end and text and the Dropped line exactly, so a wrong push, a kept empty cue or a wrong original number is rejected
- Corner cases: The check parses fixed.srt leniently (extra blank lines, trailing spaces and CRLF are accepted) and an input cue with no text would not parse (srt.py:parse needs 3 lines), but none of the five files has one

Feedback from human on verifiers:

TBA
