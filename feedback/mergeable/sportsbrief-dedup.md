# [ ] sportsbrief-dedup

**Decision: Mergeable into sportsbrief-budget, which is kept. Same job (an editor putting together a sports brief): first drop the stories that are near-copies of one that already ran, then fit the most important of the rest into the word limit; in the merged task the editor asks in plain words ("flag the near-copies"), with the overlap measure and the same-numbers rule left to the skill. The author gets credit**

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, newsroom stories

Difficulty: TBA
  - Reason: TBA

Skill summary: It finds the stories in a newsroom export that are near-duplicate copies of an earlier story and says which story each one copies

Background (non-technical general description): News organizations that publish stories from wire services and many sources often end up with near-copies of the same story in their content management system. Editors need to spot these duplicates and know which earlier story they copy, and a standard way to do this is to compare overlapping runs of words (shingles) between texts

## [ ] Task prompt

- Example: This week's league stories from every outlet we syndicate are attached. A lot of it is the same wire copy lightly reworded. Which ones are just copies of something that ran earlier, and of what? We dedupe on 3-word shingles at 70%.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the newsroom's own duplicate rule: the same numbers in both texts and each copy pointing to the earliest story
    - Why bundle: Any newsroom or content team that syndicates stories can use it, and it can work together with other publishing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any story export in this format at any shingle size and threshold
- Reasonable: Yes
  - Reason: Finding rewritten copies of wire stories before a digest goes out is a real need
- Why this specific skill: The same-numbers condition and the earliest-copy rule are the newsroom's own and are only in the skill
- Could other common skills do it: No
  - Reason: Jaccard on shingles is well known, but the same-numbers test, the earliest-copy rule and the output format are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the duplicate stories the prompt asks for. The expected lines are computed in verifiers/stories.py by rules.duplicates from the case's stories.csv at the shingle size and threshold the prompt gives. The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every "story: duplicate of story" line exactly, so a wrong copy target or a missed story fails
- Corner cases: The code only treats a-z and 0-9 as word characters, while the skill says letters, so an accented letter would split a word. The case files have only ASCII, so it does not matter here

Feedback from human on verifiers:

TBA
