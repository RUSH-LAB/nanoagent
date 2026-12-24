# [ ] kw118-page-translate

**Decision: Drop. A coding homework exercise from an operating-systems course (translating a program's memory addresses through a lookup table), not a realistic daily task; the rules are the standard textbook ones, which any model can simulate without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, virtual memory

Skill summary: It translates the memory addresses a program uses into the real addresses in the computer's memory using a lookup table, and reports any access that fails because the page is missing or not allowed

Background (non-technical general description): Operating systems use virtual memory, in which programs use virtual addresses that are mapped to physical memory through a page table. Operating-systems courses teach how to translate addresses by hand and what faults occur when a page is missing or not allowed to be written. The rules are summarized in the skill.

## [ ] Task prompt

- Example: I keep getting this OS homework problem wrong, can you work it out so I can compare? Page size is 8 bytes, there are 4 virtual pages and 2 physical frames. Page table: page 0 is valid, frame 1, writable. Page 1 is valid, frame 0, read only. Page 2 is not valid. Page 3 is valid, frame 1, read only. Translate these accesses in order: read 0, write 7, read 8, write 9, read 15, read 16, write 23, read 24, write 30, read 31, read 32.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone studying operating systems or checking a paging model can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any page table and access list
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It fixes the order of the checks (address fault, page fault, protection fault) and the answer line format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every access's result, which is what the prompts ask. The expected lines come from logic.py; the tables are typed from the prompt (cases 1, 3, 5, which I compared to the prompts) or read from the attached csv and trace files (cases 2, 4). The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every access's result and physical address is compared
- Corner cases: The check lowercases the reply and turns underscores and runs of spaces into one space, so 1. OK 8 or 1. page_fault passes although the skill gives only the lowercase spaced form; this accepts right answers only. Case 3 has the address 8192, just past the end, and case 5 a write to a swapped-out page, and the order of checks in logic.py handles both as the skill says

Feedback from human on verifiers:

TBA
