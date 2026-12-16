# [ ] aiib-delegation-entitlement

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: Each traveler needs flight times added up over their own legs, a senior-role check, a walk up the reporting chain and a fare difference, drawn from several exported files, and many small traps (exactly four hours, grade is not a senior role, same-unit budget holder) make an exact answer easy to miss

Skill summary: It works out which cabin each member of an AIIB travel delegation is entitled to, what they pay for any upgrade they asked for, and who has to approve each trip

Background (non-technical general description): AIIB is the Asian Infrastructure Investment Bank, a multilateral development bank based in Beijing that started operating in 2016. Like other development banks, it has internal rules for staff who travel on bank business, which the task calls its official-travel directive. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Hi! Infrastructure is sending four people to Jakarta for the mission on 15 March. Yuki asked for business, Priya Nair from Climate is joining us and asked for first, Kwame is happy in economy, and Sam, who's coming straight from his site visit in Ho Chi Minh City, asked for business. I've put the travel desk's quote in the folder along with the staff directory and org units exports from the HR portal. Can you work out what everyone is entitled to, what they'd pay for anything above that, and who needs to sign off on each trip?
- Natural or too structured: Natural
  - Reason: This seems to be a user prompt that a real user would enter

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: Assumes the organization units and report relations of a company are exported in CSV. The skill is dependent on how the company is organized, and it follows AIIB's own travel rules
    - Why bundle: All users in the company can use this skill, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any AIIB delegation travel question, not just this prompt
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Because it applies AIIB's own travel rules, which are specific to this organization
- Could other common skills do it: No
  - Reason: Common skills do not know the AIIB official-travel directive, so basically this is a skill that is specific to AIIB, and it applies that directive to whatever org chart the user's staff directory and org units exports give

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each traveler's cabin, upgrade levels, payment and approvers. The expected lines are computed by rules.entitlement from the case's staff directory, org units and quote (delegation.py:95-119); in case 003 the fares and flight times are pasted from the prompt (verifier_003.py:7-11). The traveler purposes and requested cabins are written in by hand for each case. The line format follows the skill
- Too vague, what it would miss: Not too vague; every traveler's line must match exactly (name, cabin, levels, amount, approver, budget holder), each once, in any order
- Corner cases: Names are case sensitive and must match the directory exactly, though spaces around | are normalized (delegation.py:126). In case 002 the prompt never names the person writing it, but the expected answer has a line for Nina Popescu, so the agent has to infer the name from the files. Only the final reply's last answer block counts

Feedback from human on verifiers:

TBA
