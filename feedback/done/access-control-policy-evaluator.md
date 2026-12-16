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
