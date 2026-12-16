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
