---
name: score-algebra-papers
description: Grade a set of handwritten Algebra II responses using the accompanying Regents scoring rubric and return a batch total.
---

# Score handwritten Algebra II papers

Read the general mathematics rating rules in rules.png and the item guidance in rubric.png. Match the question number on the papers to the relevant rubric if the sheet covers several questions. The bracketed numbers are the available credit levels.

Each letter identifies one paper. A-1.png is the first page of paper A. If there is an A-2.png, read it together with the first page before assigning one score. Inspect the handwriting, graph marks, intermediate work and final answer. Credit only the work shown, allowing equivalent methods as described in the rules. Use the specific partial-credit criteria for the item. Sum the raw credits across the papers without scaling.

## Output format

End the reply with an `<answer>` block closed by `</answer>`. Inside, give one line per paper in alphabetical order, with the capital paper letter, a colon, a space and the raw credit as an integer. Finish with a line starting with `Total: ` followed by the sum as an integer. Use ordinary decimal digits without leading zeros. Include nothing else in the block.
