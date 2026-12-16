# [ ] access-control-policy-evaluator

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, access control

Difficulty: Medium
  - Reason: The job is one script that expands nested groups and rule inheritance, then writes two sorted tables; it is a single pass over one file, but the inheritance blocking, deny-beats-allow and no-implied-actions rules are easy to get subtly wrong

Skill summary: It works out which groups each user belongs to, including through nested groups, and whether every user is allowed or denied each action on each resource under an access policy

Background (non-technical general description): Access control policies decide who may do what to which files or systems, and are used by IT and security administrators of cloud drives, operating systems and cloud platforms. Users are put into groups (which can nest inside other groups), rules allow or deny actions on resources such as folders, and permissions are often inherited down a folder tree, with an explicit deny typically overriding an allow. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Can you go through the permissions on the studio's shared drive? I exported them, the file's attached. I want to see exactly who can view and edit what, and which groups everyone ends up in.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The user expects the policy to have been exported to a JSON file in a set structure, and this skill only makes sense if the policy is exported in that structure
    - Why bundle: Policy management could be one part of the user's business, so this skill is a bundle that can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: As long as the user asks something about access permissions, this skill would work
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: People in a company that uses this policy structure will need this skill
- Could other common skills do it: No
  - Reason: Other common skills cannot do it because they cannot know what to output without first reading the policy structure

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the two files the skill asks for. The expected rows are computed from the case's policy.json by a solver in verifiers/policy.py (acl.py:49), and for case 005 from the policy the message gives. Header, row order, true/false, reasons and the ; joined sorted lists all follow the skill's Output format, but the file names memberships.csv and decisions.csv appear only in the skill, not in any prompt
- Too vague, what it would miss: Not too vague; it compares every row of both files exactly, including the allow and deny rule IDs
- Corner cases: acl.py:59 strips every cell and skips blank rows, so extra spaces, blank lines and a BOM are accepted. Rows are compared by position (acl.py:74), so a right file in another order is rejected, which the skill states

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #100 (WyattBellinger, wb20): Wb20 task cases
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/policy.json and verifiers/verifier_006-010.py added, each using the task's shared solver on the case's policy.json; skill, solver and cases 001-005 unchanged. 006 a Finance group and a finance group after a directory migration (case-sensitive group ids); 007 a user and a group both named deploy; 008 a deny for rotation students that does not cover the folder Noor deleted from; 009 folders known only by number; 010 billing-admins and whether an admin there can read everything
- Review points it touches: Verifier, Corner cases: adds group ids that differ only in case (006), a user and a group with one name (007) and a deny whose scope is narrower than the person thinks (008). Task prompt: five more prompts
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (Medium, RAG/access control; one natural prompt, verifier computed by code) | Still holds: PR #100 adds cases 006-010 only; skill, solver (verifiers/policy.py) and acl.py are unchanged |
| Task prompt | Natural: "Can you go through the permissions on the studio's shared drive? ..." | Natural: 008 "I thought we had blocked the rotation students from deleting anything in raw data, but Noor just deleted files out of one of the sequencing runs by accident..." is a real complaint with a reason to ask; no prompt names the output files |
| Skills | evaluate-access: nesting, propagate/inherit, deny beats allow, no implied actions, case-sensitive sorted CSVs | Unchanged (no diff in skill/ since 5e473e8e4) |
| Verifier | Every row of both CSVs compared exactly, expected rows from the case's policy.json by verifiers/policy.py | Same: verifier_006-010.py call `expected("<case>")`, which reads use-cases/files/<case>/policy.json (acl.py:14-16); 007 and 009 attach it as access-policy.json and permissions-export.json, same file. Every rule the new cases hinge on is stated in the skill |
| Use cases | 001-005 | 001-010, each new case turns on a different skill rule: 006 groups `Finance` vs `finance` (case-sensitive IDs); 007 user `deploy` and group `deploy` (user deploy is only in `everyone`); 008 `students-no-delete` has no `propagate`, so Noor's delete is allowed in raw-data/sequencing-runs (checked with the solver); 009 numeric folder IDs, so the sort is by character (`1150` < `20734` < `3301` ... `90211`, and `c-1007` before `c-998`); 010 `admin` does not imply `read`, so grace.ho gets default-deny reading billing and billing/customers. The policies are invented but plausible, as in 001-004. 006 is the weakest: its case-sensitivity trap is close to 005's capital `Leads` |
| Difficulty | Medium | Medium: one script still solves every case; the new cases add traps (propagate default, sort order, user/group name clash) but no new kind of work |

- Open points from the staff review: The file names memberships.csv and decisions.csv appear only in the skill and in no prompt: still open, and the five new prompts don't name them either (use-cases/006-010.json). That is acceptable, since the skill states them. Rows are compared by position (acl.py:73-75), which the skill states: unchanged. "Unique and specific: No": unchanged, because the skill is unchanged.
- New problems: none. `./run.sh check` could not run in this worktree (no .venv). I recomputed the expected files for 006-010 with the task's solver: 60-96 decision rows each, no validation errors.
- **Suggested decision: done** — The PR adds five different, natural cases on the unchanged skill and code-computed verifier; nothing in the staff review is invalidated.
