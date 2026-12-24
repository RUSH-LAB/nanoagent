# [ ] shape-scene-qa

**Decision: Drop. A test of the model's vision rather than a need for a skill: counting and placing colored shapes in a computer-generated picture (like the CLEVR research benchmark) depends only on how well the model sees, and the skill only defines "left of" and "nearest"**

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, shape pictures

Skill summary: It answers questions about the colored shapes in a picture, such as how many red shapes sit left of the big blue square or what color the shape nearest a circle is

Background (non-technical general description): This is a visual question-answering task of the kind used to test image understanding: a simple picture of colored shapes is shown, and questions ask about counts, colors and positions relative to other shapes. Questions of this style are used in research on whether AI systems can reason about what they see

## [ ] Task prompt

- Example: My daughter's worksheet asks "How many circles are to the left of the green square?" and she says 3. Can you check? Picture attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a worksheet or puzzle of colored shapes can use it, and it can work together with other image skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about the shapes in a picture like this
- Reasonable: No
  - Reason: It tests the model's vision, not a skill
- Why this specific skill: It fixes how positions are measured (by centers, left of compares x only) and what form each answer takes
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one answer the prompt asks for. The expected answer is computed from the attached PNG by the pixel detector in verifiers/detect.py and the rules in questions.py, with the question pasted in each verifier file. The Answer line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the answer exactly, such as a count in digits, yes or no, or a lowercase color or shape
- Corner cases: None found; a tie for nearest would raise IllPosed in questions.py rather than give a wrong key. The key depends on the detector reading the pictures right, for example when shapes touch

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: yes (caption-writer's files left out; on the merged branch the 10-case check passes for all nine tasks)
- What changed: cases 006-010 added, each a PNG scene and a verifier: 006 triangles below the large green square, 007 the color of the circle nearest the small purple circle, 008 the size of the circle nearest the red triangle, 009 whether anything blue is below the yellow triangle (no), 010 large shapes left of the small gray circle.
- Review points it touches: Decision: the drop (a test of the model's vision, like CLEVR, not a need for a skill) is not addressed: the new cases are more computer-generated scenes.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Drop: it tests the model's vision (CLEVR-style shape scenes), and the skill only defines "left of" and "nearest" | Still holds: PR #64 added only cases 006-010, the same kind of computer-generated scenes; skill and verifier code are unchanged |
| Task prompt | Natural (a parent checking a worksheet answer) | Natural, same style: 006 "My son is stuck on his maths homework. The question under the picture is \"How many triangles are below the big green square?\" I've taken a photo of the page." But the "photo" is a clean 480x320 rendered PNG (1.4 KB), not a photo |
| Skills | Fixes how positions are measured (centers; left of compares x only) and the answer form | Unchanged (`skill/shape-picture-questions/SKILL.md`, 29 lines): the same center, left/right/above/below, nearest and answer-form rules |
| Verifier | Computed by code: detect.py reads the PNG, questions.py answers; exact Answer line | Unchanged code; 006-010 use the same `scene.expected` on their own PNG. Every rule it applies is in the skill. Running the detector gives 006 `2`, 007 `red`, 008 `large`, 009 `no`, 010 `5`, all with one matching anchor |
| Use cases | 001-005 | 001-010. 006 (below; a triangle far to the right still counts) and 010 (count by size; the parent says 3, the answer is 5) test the skill's rules. 007 is weak: both red circles are the obvious candidates, so picking the wrong circle still gives `red`. 009 is trivial: the only blue shape (y=49) is plainly above the triangle (y=198). Same template as 001-005 |
| Difficulty | Not rated (the review gives the type, parsing of shape pictures) | Unchanged: the scenes have 5-9 shapes, and the main difficulty is still seeing them |

- Open points from the staff review: the drop reason (a vision test, not a need for a skill) is still open: PR #64 only added scenes from the same generator (`git diff 5e473e8e4 HEAD -- tasks/shape-scene-qa` adds 15 files, no skill or verifier change).
- New problems: 007's answer does not change under the plausible mistake (the circle nearest the small purple circle at (75,189) is the large red circle at (77,103); the next candidate, the small red circle, is also red), and 009 has a trivial `no`. Prompts 006 and 007 (`IMG_3107.png`) describe a photo, but the files are clean renders.
- **Suggested decision: visual-game** — the new cases are more synthetic shape scenes, so the reason for dropping it still holds; no fix in the PR addresses it.
