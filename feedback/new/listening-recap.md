# [ ] listening-recap

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:


## Updates from student PRs

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: new task. SKILL.md (a recap for a period from Spotify's extended streaming history: total minutes, top 5 artists by minutes, top 5 songs by plays; UTC dates, music only (no podcasts or audiobooks), incognito plays excluded, a song is title + artist not URI, a play is at least 30 s, minutes floored, stated tie-breaks); env/ with no dependencies; 10 cases, each with one to three Streaming_History_Audio_*.json files (a full year, a classical listener, 2024, April-June, June-August with audiobooks, October-November); solver verifiers/recap.py and verifier_001-010.
- Review points it touches: every field is empty (new task).
- Your update:
