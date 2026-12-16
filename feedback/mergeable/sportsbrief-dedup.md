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

## Updates from student PRs

### PR #105 (haotianxia, hx50): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/ and verifiers/verifier_006-010.py added, each using the shared solver; skill, solver and cases 001-005 unchanged. 006 an export sorted by outlet with story IDs out of publication order; 007 a running story republished with new scores (no duplicate, answer 'Duplicates: none'); 008 one-line briefs shorter than the shingle; 009 a pair exactly at the threshold and a copy differing only in punctuation; 010 single-word shingles with reordered sentences
- Review points it touches: Verifier, Corner cases: adds a pair exactly at the threshold (009), texts shorter than the shingle (008) and an updated story that is not a copy (007). Task prompt: five more prompts
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into sportsbrief-budget (dedup first, then fit the rest into the word limit) | Still holds: PR #105 added cases only; the job is still the first half of the sportsbrief-budget editor's workflow |
| Task prompt | Natural ("Which ones are just copies of something that ran earlier, and of what? We dedupe on 3-word shingles at 70%.") | Natural: 006 "Export for Tuesday through Thursday is attached. Same question as every week: which of these stories are copies of something that already ran…". 008 ("I know the check was built for full stories, but run it as is") and 010 ("Product is testing a looser matcher… single-word shingles") are a little staged but plausible |
| Skills | Shingle Jaccard plus same-numbers rule and earliest-copy rule, only in the skill | Unchanged (no diff in skill/ since 5e473e8e4) |
| Verifier | Expected lines computed by rules.duplicates from the case's stories.csv at the prompt's size and threshold | Unchanged; verifier_006-010 call the same `expected(case, SIZE, THRESHOLD)` with the values each prompt states, so still code-computed from the case's own file. No rule beyond the skill |
| Use cases | 001-005 | 001-010. Different in substance: 006 export out of order with tied times (r03/r08 both 16:00, ID breaks the tie; r01 copies the earlier r06); 007 running gamer updates, every high-similarity pair has changed numbers, answer `Duplicates: none`; 008 ticker briefs at or below the shingle size (one-shingle texts); 009 pair exactly at 75.0% (r01/r02) and a punctuation-only copy (r05); 010 k=1 with reordered sentences, and "6,412" vs "6412" (r04/r05) which the numbers rule splits into different sets, so r05 is kept and r06 copies r04. Data is invented but realistic. Weakest: 010's r05, a comma in a number flips a verbatim copy to "update"; it follows the skill's "runs of digits" literally but a real editor would call it a copy |
| Difficulty | TBA | Easy to medium: a short script; traps are the tie order (006), the exact-threshold pair (009), short texts (008) and the number-format split (010) |

- Open points from the staff review: accented letters, code uses `[a-z0-9]` (tasks/sportsbrief-dedup/verifiers/rules.py:15) while the skill says "letters" (skill/dedup-stories/SKILL.md:14): still open, still harmless because all ten stories.csv files are ASCII only (grep for non-ASCII finds nothing). Difficulty TBA: still TBA in the staff part.
- New problems: none from the PR. Pre-existing in the verifier: rules.py carries leftover code from another layout, a docstring naming a nonexistent tests/test_rules.py (rules.py:3), DATA_SHA256 for "week-01..03" corpora (rules.py:23), stamp_problem (rules.py:42) and corpus_problem (rules.py:152), none used by stories.py; worth trimming if merged. Case 010's "6,412" vs "6412" (see Use cases) is a debatable answer, not a wrong one.
- **Suggested decision: mergeable** — the new cases are distinct and correctly computed, but the task is still the dedup step of sportsbrief-budget's job; cases 006-010 (especially 006, 007, 009) are good candidates to carry into the merged task.
