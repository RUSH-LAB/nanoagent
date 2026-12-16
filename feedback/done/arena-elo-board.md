# [ ] arena-elo-board

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, model evaluation

Difficulty: Easy
  - Reason: The job is one short script that sorts the votes by time, drops duplicate, same-model and invalid rows, and applies the rating formula given in the skill; the only traps are the skip rules and keeping ratings unrounded

Skill summary: It turns a list of head-to-head model votes into a leaderboard that rates each model and shows how many times it won, lost and tied

Background (non-technical general description): Elo is a rating system originally invented for chess that raises or lowers a player's score after each head-to-head result. AI model arenas, where people vote on which of two anonymous chatbot answers is better, use it to rank models on a public leaderboard. Anyone running or reporting on such a comparison needs to turn the raw votes into ratings

## [ ] Task prompt

- Example: Can you turn this week's arena votes into a leaderboard? The export is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the arena's own export columns, its vote values and its rules for which votes count (first vote of a battle, no self-play, tie (bothbad))
    - Why bundle: Anyone who runs an arena can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any arena export, whatever week or board settings
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The leaderboard order and format come from this arena's own conventions
- Could other common skills do it: No
  - Reason: The arena's conventions are specific

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the leaderboard and the skipped ids the prompt asks for. The expected lines are computed from the case's CSV by a replay in verifiers/elo.py (arena.py:30-46), with the start rating and K taken from the prompt in cases 002 and 004. Every format rule is in the skill's Output format. arena.py:39-44 refuses a case whose ratings sit near a rounding boundary
- Too vague, what it would miss: Not too vague; it compares every line exactly: place, model, rating to 2 decimals, W-L-T counts and the skipped ids in order
- Corner cases: The solver sorts by the timestamp text only (arena.py:33), so rows with the same timestamp stay in file order, which the skill does not say. Lines are compared after stripping only, so a rating with another number of decimals is rejected, as the skill requires

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, rl165): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the new verifiers use the existing solver; the 10-case check passes on the merged branch. Difficulty (Easy): PR reports Codex 3.20–5.50 mean tool calls per task over its ten tasks, 100/100 right
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (Easy; natural prompt, custom+bundle skill, exact code-computed verifier) | Still holds: PR #78 added only cases 006-010; skill, `elo.py` and `arena.py` are unchanged (`git diff 5e473e8e4 HEAD` shows 146 insertions, all new cases) |
| Task prompt | "Can you turn this week's arena votes into a leaderboard? The export is attached." Natural | Natural in wording, but 006, 008, 009 name the traps: "retried an interrupted vote under the same battle id, and the two shards got concatenated without sorting" (006), "without re-sorting" (008), "forgot an ORDER BY ... a few duplicate vote rows slipped in" (009). 004 already did this; 007 and 010 only give K/start values |
| Skills | `rank-arena`: skip rules, Elo formula, sort/tie-break, `<answer>` format | Unchanged |
| Verifier | Replay of the case's CSV in `verifiers/elo.py` via `arena.py:30-46`; exact line compare; rounding-boundary guard | Unchanged; new verifiers call `leaderboard()` on their own CSV with the prompt's start/K (007: K=40; 008: 1600/20; 010: 1400/12), matching the prompts. No rule beyond the skill |
| Use cases | 001-005 | 001-010. Substance differs: 006 the first-by-time row of c601 has an empty winner, so the later valid c601 is also skipped (subtle, stated by the skill's "whether that earlier row counted or was skipped"); 007 mostly `tie (bothbad)` plus `both_bad` invalid; 008 all-tie board with two exact rating ties (1610.00, 1590.00) so the alphabetical tie-break decides; 009 triple battle_id and `model_c`; 010 24 rows, 6 models, all skip rules. Weak: 008 has only one decisive vote (ap-01) of 5 counted, so ratings are near-trivial; all ten reuse the same three skip rules, so 006-010 add little beyond 001-005 apart from 006's trap and 008's tie-break |
| Difficulty | Easy | Still Easy; PR reports 100/100 Codex correct over its tasks. 006's skipped-duplicate-claims-the-id trap is the only real step up |

- Open points from the staff review: same-timestamp rows keep file order (`arena.py:33`) and the skill does not say so — still open, but no row in 006-010 shares a timestamp with another, so no case depends on it. No other open issues were raised.
- New problems: none blocking. Expected answers computed by running each verifier's `leaderboard()` (no ValueError from the rounding guard): 006 `Skipped: c601, c601, c605, c609`, 008 `1. claude-3-5-sonnet 1610.00 1-0-2 / 2. llama-4-scout 1610.00 1-0-2`, 010 six models with `Skipped: bk-05, bk-09, bk-05, bk-18, bk-11`. `./run.sh check task=arena-elo-board` could not run in this worktree (no root `.venv`).
- **Suggested decision: done** — The PR only adds five cases that use the unchanged skill and solver and are computed from their own CSVs; the prompts that hint at the traps (006, 008, 009) are a mild weakness, not a reason to reopen.
