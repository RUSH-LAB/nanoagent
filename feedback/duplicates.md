<!-- markdownlint-disable MD024 -->

# Duplicates

When different students submitted the same skill, every author gets credit, and only one task is kept: the first in alphabetical order. Each section below is a task not kept, naming the task that is.

## [ ] ce52-subtitle-gap-planner

**Decision: Duplicate. Same job and rules as ce52-subtitle-timeline-repairer, whose cases already cover every rule this one tests and more (submissions/invalid.json). The tasks it repeats are kept. These tasks stay kept as first decided, even though this one comes first in alphabetical order. Every author gets credit**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: video subtitles, timing repair

Skill summary: It shifts a video's subtitles in time, keeps them inside the video, leaves a small gap between lines, and drops any line left with no time on screen

## [ ] chess-best-move

**Decision: Duplicate. Same job as chess-forced-mate (mate in one is its simplest case) and chess-app-move (reading the position from a board picture) (submissions/invalid.json). The tasks it repeats are kept. Every author gets credit**

Author: N/A (andrewhamara)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: chess, puzzle solving

Skill summary: It looks at a picture of a chess board and finds the one move that wins the game right away with checkmate

## [ ] cipher-crack

**Decision: Duplicate of av-mystery-cipher, which is kept. Cracking a Caesar shift is one of the six ciphers av-mystery-cipher already covers, and any model can do it without the skill. Both authors get credit**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, cryptography

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a secret message where every letter was moved the same number of places along the alphabet, it tries all 26 possible moves, finds the one that gives readable English, and says what the message is and which letter was the key

Background (non-technical general description): The Caesar code is one of the oldest and simplest secret codes: every letter is replaced by the letter a fixed number of places later, so with a move of 3, "CAT" becomes "FDW". It shows up in geocaching hints, kids' secret notes, puzzle hunts and escape rooms. Since there are only 26 possible moves, anyone can crack it by trying them all and seeing which one reads as English

### [ ] Task prompt

- Example: The final hint on this geocache page is encrypted, and the cache description says it's a Caesar shift. Here it is: VYYU EXNOB DRO DRSBN LOXMR PBYW DRO LBSNQO. What does it say?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a shifted message can use it, and it can work together with other puzzle or text skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Caesar shift message, not just these prompts
- Reasonable: Yes
  - Reason: People do get stuck on shifted hints in puzzles and old notes
- Why this specific skill: The skill fixes what the key means (the letter it was enciphered with) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the key and the message the prompt asks for. The message is computed from the ciphertext by a shift function in verifiers/cases.py, and only the key letter is typed by hand per case. Both lines, uppercase, and the exact two-line block are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the Key line and the Message line exactly, so a wrong key or one wrong letter is rejected
- Corner cases: Spaces inside a line are collapsed in reply.py, so a message with doubled spaces would be accepted; otherwise none found

Feedback from human on verifiers:

TBA

## [ ] city-weather

**Decision: Duplicate. Same job and rules as weather-alert; this one only adds the order of the list (submissions/invalid.json). The tasks it repeats are kept. These tasks stay kept as first decided, even though this one comes first in alphabetical order. Every author gets credit**

Author: N/A (BenjaminT2048)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: weather history, city comparison

Skill summary: It checks which of 40 big world cities were hottest, coldest or wettest past a chosen limit on a past day

## [ ] mate-in-n

**Decision: Duplicate. Same job and rules as chess-forced-mate, whose cases already cover more (submissions/invalid.json). The tasks it repeats are kept. Every author gets credit**

Author: N/A (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: chess, puzzle solving

Skill summary: It finds the first move that forces checkmate within one or two moves however the other side defends, and shows one way the game ends
