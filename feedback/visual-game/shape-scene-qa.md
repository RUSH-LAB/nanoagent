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
