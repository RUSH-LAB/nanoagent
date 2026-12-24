# [ ] ce52-pixel-layer-compositor

**Decision: Drop. Working out the lights from the drawing is standard drawing-file behaviour that any model knows; it is a short coding exercise any model can do without the skill, and a real maker would use a pixel editor instead**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, LED displays

Skill summary: It takes a design made of overlapping shapes and works out which colour each light on a small LED sign should show

Background (non-technical general description): Small RGB LED matrices, such as 8x8 grids of programmable lights, are used in hobby electronics and displays. Makers often draw icons for them in Inkscape, a free vector-graphics editor whose files are SVG, and then need the exact colour of each light to put into their code. Overlapping shapes in the drawing decide which colour ends up on each light

## [ ] Task prompt

- Example: I drew a little heart for the 8x8 LED matrix on my desk, it's heart.svg from Inkscape. What colour should each LED be?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one convention for LED matrix designs: one SVG unit per LED, a fixed palette where black is off, and Inkscape layers that stack and hide
    - Why bundle: Anyone who designs icons for small LED matrices can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any rectangle design for an LED matrix, not just this one file
- Reasonable: No
  - Reason: A real maker would draw the icon in a pixel editor, and reading the SVG is a short coding exercise
- Why this specific skill: The agent needs the skill's rules for layers, hidden layers, translate, clipping and what black means
- Could other common skills do it: No
  - Reason: The palette to letter mapping, black as off and the answer form exist only in the skill, so a generic SVG skill would not give the LED letters

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the LED rows the prompt asks for. The expected rows are computed from the case's own svg by leds.py:scene (visible layers, translate) and a cell by cell painter (checks.py:expected_grid), not pasted, and the letters and row order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every row exactly, so a wrong colour, a shown hidden layer or an unclipped shape is rejected
- Corner cases: None found in the five files; the parser reads only layers directly under the svg, a translate written exactly as translate(dx,dy) and lowercase hex fills, which is all the skill allows

Feedback from human on verifiers:

TBA
