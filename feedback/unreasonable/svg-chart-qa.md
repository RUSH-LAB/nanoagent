# [ ] svg-chart-qa

**Decision: Drop. The charts are of well-known public data (Paris 2024 golds, Ohio's electoral votes, Federer's Grand Slams), which anyone looks up rather than measures off a chart; measuring the bars is a coding exercise (parse the SVG, divide by pixels per unit), and like shape-scene-qa it tests chart reading rather than a skill**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, chart reading

Skill summary: It answers questions about a vertical bar chart that has no value labels by measuring the bars against the chart's axis scale

Background (non-technical general description): SVG is a standard format for vector graphics on the web, and charts are often published as SVG files. When a bar chart has no value labels, the only way to read a value is to measure the bars against the axis scale, which is what an analyst or accessibility reviewer might need to do

## [ ] Task prompt

- Example: Our designer sent over this chart of the Paris 2024 gold medal table for the newsletter, but stripped the numbers off the bars. How many more golds did Japan win than Great Britain?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on how these charts are drawn in SVG (rect bars, light gridlines, tick text anchored at the end, labels anchored in the middle)
    - Why bundle: Anyone with an unlabeled SVG bar chart can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any chart of this form and any question about it
- Reasonable: No
  - Reason: Public data anyone looks up; measuring the SVG is a coding exercise
- Why this specific skill: It says which gridline to use as the top, since the picture height and the tick text are off by a few pixels
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one value, difference, count or label the prompt asks for. The expected answer is computed from the case's chart.svg geometry (chart.py read_chart) and the answer format is in the skill
- Too vague, what it would miss: Not too vague; it compares the answer exactly, though case is ignored for labels
- Corner cases: Label case is ignored (casefold), which the skill does not say. A tie for largest or smallest label would pick the first bar, but no case asks for a label

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added, each a chart.svg and a verifier: 006 Toronto's value, 007 Celtics minus Lakers titles, 008 how many bars are above 5 (two sit exactly on 5, per the PR), 009 the smallest category, 010 the largest value.
- Review points it touches: Decision: the drop (well-known public data anyone looks up, measuring bars is a coding exercise, tests chart reading not a skill) is not addressed: 007 is again public data (NBA titles) and the skill is unchanged.
- Your update:
