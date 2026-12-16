# [ ] gapmap-venn-regions

**Decision: Mergeable into gapmap-concept-normalize, which is kept as the base of the merge (in [technical/gapmap-concept-normalize.md](../technical/gapmap-concept-normalize.md): valuable but too technical for the release). Another step of the same job, a literature review (evidence gap map), by the same author: sorting a review's papers into the regions of a three-circle Venn diagram of their topics, to show where research overlaps and where it is missing; all the GapMap steps can be merged later into one literature-review helper skill. The author gets credit**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, paper tagging

Difficulty: TBA
  - Reason: TBA

Skill summary: It sorts a tagged list of papers into the seven regions of a three-circle Venn diagram for three chosen tags, to show where research overlaps and where it is missing

Background (non-technical general description): A Venn diagram of three overlapping circles has seven regions, showing which items share which of three labels. Researchers use this to see where a literature overlaps across three topics and where nothing has been written, which is a common way to spot research gaps. The task sorts tagged papers into those regions

## [ ] Task prompt

- Example: For the lit review chapter of my thesis I want a three-circle Venn figure from my reading list, which is attached with my tags. The circles are nlp, speech and deep learning, in that order. Which papers go in which part?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the researcher's papers.csv with its Paper and Tags columns
    - Why bundle: Anyone with a tagged paper list can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any three tags on any tagged paper list
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Tags must match as whole strings and regions are named in the person's order
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the seven regions the prompt asks for. The expected lines come from a solver in verifiers/ (rules.py regions) run on the case's papers.csv with the three tags from the prompt. The seven line layout is in the skill's Output format
- Too vague, what it would miss: Not too vague; every region's ids must match exactly, so a loose tag match such as llms for llm fails
- Corner cases: None found; ids are sorted by the verifier and the skill says sheet order, but all five sheets list ids in ascending order, and a paper with an empty Tags cell is left out as the skill says

Feedback from human on verifiers:

TBA
