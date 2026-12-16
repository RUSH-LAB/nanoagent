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
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added, each a PNG scene and a verifier: 006 triangles below the large green square, 007 the color of the circle nearest the small purple circle, 008 the size of the circle nearest the red triangle, 009 whether anything blue is below the yellow triangle (no), 010 large shapes left of the small gray circle.
- Review points it touches: Decision: the drop (a test of the model's vision, like CLEVR, not a need for a skill) is not addressed: the new cases are more computer-generated scenes.
- Your update:
