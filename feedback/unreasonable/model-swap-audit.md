# [ ] model-swap-audit

**Decision: Drop. Exact text matching against reference answers cannot detect a swapped AI model in practice (even the same model with randomness off does not repeat its replies character for character), so the task only works on made-up logs; it is a technical vendor-auditing job, and comparing texts for exact equality is a general coding exercise any model can do without the skill**

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, LLM api auditing

Skill summary: It checks a log of LLM API calls to spot calls that were secretly answered by a different model than the one claimed, by comparing each answer with what every known model gives for the same test prompts, and flags the calls that cannot be checked

Background (non-technical general description): Companies that buy access to large language models through an API (a paid service for sending prompts and getting answers) may worry that the provider quietly serves a cheaper model than the one named. At temperature 0 a model gives nearly repeatable answers, so a log of calls can be compared against known reference answers to check which model really responded. The people who need this are teams auditing their AI vendor

## [ ] Task prompt

- Example: Our provider swears every call in the attached log was served by the model it names. I've also attached our reference outputs, each known model's exact answers at temperature 0 on our probe prompts. Can you check every call and save the verdicts as audit.csv? A few of the outputs look slightly off to me.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the team's own references.json and api_log.jsonl formats and on its rule that only temperature 0 probe calls can be verified
    - Why bundle: Anyone who checks an LLM provider for swapped models can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any call log checked against any set of reference outputs
- Reasonable: No
  - Reason: The exact-match method does not work on real API calls, so the task only works on made-up logs
- Why this specific skill: The verdict rules (unverifiable, genuine, swapped, unknown) and the exact match requirement are defined only in the skill
- Could other common skills do it: No
  - Reason: Other common skills would not know to skip non zero temperature calls or to never name the closest model

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the audit.csv the prompt asks for. The expected file is computed by audit() in verifiers/audit.py from each case's references.json and api_log.jsonl, so nothing is pasted. The header, lower case verdicts and sorted models joined by ; are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every row exactly, so a wrong verdict or a missing matched model fails
- Corner cases: None found; cells are stripped and a BOM is accepted, which is more lenient than the skill but never accepts a wrong verdict

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, rl165): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Decision (drop: exact text matching cannot detect a swapped model in practice; made-up logs): not addressed. Verifier: the 10-case check passes on the merged branch
- Your update:
