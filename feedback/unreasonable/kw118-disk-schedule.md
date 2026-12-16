# [ ] kw118-disk-schedule

**Decision: Drop. A coding homework exercise from an operating-systems course (the order a hard disk's arm visits waiting reads, and how far it moves), not a realistic daily task; the rules are the standard textbook ones, which any model can simulate without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, disk scheduling

Skill summary: An old-style hard disk reads data with an arm that moves back and forth over numbered rings (like a record player's needle). When several reads are waiting, a rule decides which one the arm goes to next: in the order they came, the nearest one first, or sweeping in one direction like an elevator and then turning back. Given where the arm is, the waiting reads and the rule, it works out the order the arm visits them and how far it moves in total; for example, with the arm at ring 53 moving down and reads waiting at 98, 183, 37, 122, 14, 124, 65 and 67, the elevator rule visits 37, 14, goes down to 0, then comes back up for 65, 67, 98, 122, 124 and 183, 236 rings in all

Background (non-technical general description): The less the arm moves, the faster the disk answers, so computers use rules to choose the order of waiting reads. Computer science courses on operating systems teach these rules, and students work out the order and the total movement by hand in homework and exams

## [ ] Task prompt

- Example: Checking my OS homework. Disk with 200 cylinders (0 to 199), head at 53 and moving toward 0, queue is 98, 183, 37, 122, 14, 124, 65, 67. What's the SCAN schedule and the total head movement?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone studying operating systems or simulating disks can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any disk, head position and queue
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It fixes the conventions: SCAN runs to the end of the disk before turning, SSTF ties go to the lower cylinder, and the direction comes from the previous request
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the path and total head movement for each policy the prompt asks for, in the order asked. The expected lines come from oracle.py run on values typed from the prompt (including direction down for case 1 and up from the previous request for case 3). The formats are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the whole path and the total exactly
- Corner cases: None found; case 2 has an SSTF tie (45 and 55 from head 50) and oracle.py serves the lower cylinder as the skill says, and case 5 has repeated requests that are listed twice. If the head sat on the last cylinder with requests behind it, oracle.py would list that cylinder twice, which matches the skill but no case has it

Feedback from human on verifiers:

TBA
