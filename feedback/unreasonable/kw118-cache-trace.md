# [ ] kw118-cache-trace

**Decision: Drop. A coding homework exercise from a computer architecture course (tracing which memory reads a processor's cache finds, and what it throws out), not a realistic daily task; the rules are the standard textbook ones, which any model can simulate without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, CPU caches

Skill summary: A computer keeps a small fast memory (a cache) of recently used data; given a list of memory reads, it says which were found in the cache, which were not, what was thrown out, and what the cache holds at the end

Background (non-technical general description): A CPU cache is a small, fast memory that holds recently used pieces of main memory, and computer architecture courses teach how to trace accesses through one by hand. It is organised into sets and ways, and a replacement policy such as LRU (least recently used) or FIFO (first in, first out) decides what to throw out when it is full. Students and instructors use such traces to check hits and misses

## [ ] Task prompt

- Example: Can you work through this cache problem for me? A fully associative cache with 3 lines, 4-byte blocks and LRU replacement, starting empty. The byte addresses accessed are 0, 4, 8, 0, 12, 16, 0, 8, 20. Which accesses hit, what gets evicted, and what's in the cache at the end?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone studying or designing caches can use it, and it can work together with other computer architecture skills
- Unique and specific to the task prompt: No
  - Reason: It works for any cache size, policy and address list
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It fixes the conventions a trace depends on: the lowest empty way is filled first, a replaced block keeps the way, and a hit counts as a use under LRU only
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every access, the totals and each set's ways, which is what the prompts ask. The expected lines come from logic.py replaying the addresses (typed from the prompt, or read from trace.txt in case 5). The line formats are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, including which block is evicted and the way positions in the final contents
- Corner cases: None found; the FIFO and LRU cases share the same address list (cases 1 and 2), so a wrong policy is caught, and logic.py fills the lowest empty way first as the skill says

Feedback from human on verifiers:

TBA
