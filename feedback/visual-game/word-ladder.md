# [ ] word-ladder

**Decision: Drop. A word puzzle played for fun (a bet, a classroom wall, a book club challenge) and the textbook breadth-first search exercise (the classic word ladder interview problem); what counts as a real word depends on the author's word list**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, word puzzles

Skill summary: It finds the shortest chain of real four-letter words that gets from one word to another by changing one letter at a time, or shows that no such chain exists

Background (non-technical general description): A word ladder is a classic word puzzle, invented by Lewis Carroll, in which one word is turned into another by changing a single letter at a time, with every step being a real word. Puzzle makers and players want the shortest such chain. The task uses a standard list of valid words for the game

## [ ] Task prompt

- Example: Settling a bet with my partner: what's the shortest word ladder from LOVE to HATE, changing one letter at a time?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one fixed dictionary, the 3,903 four-letter ENABLE words that come with the skill, and no other word list is allowed
    - Why bundle: Anyone who plays or sets word ladders can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any pair of four-letter words
- Reasonable: No
  - Reason: A word puzzle played for fun and a textbook search exercise
- Why this specific skill: Whether a ladder exists and how short it is depends on the exact word list, which the skill supplies
- Could other common skills do it: No
  - Reason: The run has no internet access, and the word list exists only in the skill; another list would give different shortest ladders or no ladder

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer is a shortest ladder, or No ladder. The expected length comes from a breadth-first search in ladder.py over words.py, which its docstring says is the same list as the skill's dictionary. Any shortest ladder passes, as the skill says, and for cases 002 and 003 a pasted ladder is asserted to be shortest. The format is in the skill
- Too vague, what it would miss: Not too vague; it checks the two ends, every word in the dictionary, one letter changed per step, no repeats and the exact length
- Corner cases: It lowercases the answer before checking, so an uppercase ladder passes though the skill says lowercase. Case 004 (aqua to hurl) depends on the search result and is "No ladder" only if no path exists

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #68 (TheMissingPower, ll151): Add ca-overtime-payroll and whs-handicap-index
- Merged: no: its checks fail on the merged result. On a merge into this branch, complementary-or-contrastive cases 006-010 cannot compute EXPECTED (verifier_006.py: phonology.solve(*WORDS, "k", "q") raises "ValueError: too many values to unpack (expected 2)", the same in 007-010): they are written against the solver the staff rebuilt after the PR's base (47d2a858e, 7cf3bca14), and use the made-up-language word sets the staff Revise decision replaces. The PR is one commit and is not merged in part; on the same trial merge the 10-case check passes for ca-overtime-payroll, whs-handicap-index, shortest-path-grid and word-ladder. The same commit is also in #71.
- What changed: verifiers/words.py (a pasted copy of the dictionary) removed; ladder.py reads the skill's dictionary.json; SKILL.md adds "If either of the person's two words is not in the dictionary, no ladder exists"; prompts of 001, 003 and 005 no longer restate the rules; cases 006-010 added: 006 a start word not in the dictionary (blog to post), 007 the person's ladder goes through a non-word (solo to yolk), 008 a nine-word ladder through obscure words (lamb to snow), 009 zoom to text, 010 fast to slow for a running club's newsletter.
- Review points it touches: Decision (Drop: a word puzzle played for fun and the textbook BFS exercise; what counts as a word depends on the word list): not addressed. Verifier: EXPECTED would now come from the skill's dictionary.json, not a pasted copy. Skills: one rule added.
- Your update:

### PR #71 (chengostalgic, jc270; with TheMissingPower, ll151): Complete ten team tasks with deterministic verifiers and ten cases each
- Merged: no: merging it into this branch conflicts in content in tasks/complementary-or-contrastive/verifiers/phonology.py, verifier_002.py, verifier_003.py and verifier_005.py, the staff rebuild on real languages (47d2a858e, 7cf3bca14) against the student's revision of the old made-up-language version; resolving would mean choosing between staff and student content, so the merge was aborted. (Its modify/delete conflict on tasks/deadlock-doctor/verifiers/snapshot.py, a task the staff deleted, would have kept the deletion.) The PR also contains #68's commit, whose complementary-or-contrastive cases 006-010 fail on this branch. Checked on the PR branch itself, the 10-case check passes for database-crash-recovery, trace-router-packet and file-permission-check; chess-forced-mate's new cases 006-010, put on this branch next to the staff's Stockfish solver, pass the 10-case check with all ten cases.
- What changed: everything #68 changed (dictionary from the skill's dictionary.json, the not-in-dictionary rule, prompts, cases 006-010), plus answer() no longer takes a hand-picked everyday-word ladder checked against the search (verifier_002 and 003 now give only the two words), and answer lines have runs of whitespace collapsed.
- Review points it touches: Decision (Drop: a word puzzle played for fun and the textbook BFS exercise): not addressed. Verifier: EXPECTED would be the search's own ladder, with no hand-picked ladder in a verifier.
- Your update:
