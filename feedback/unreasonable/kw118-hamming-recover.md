# [ ] kw118-hamming-recover

**Decision: Drop. A coding homework exercise from a networking course (fixing one flipped bit in a Hamming(7,4) code word), not a realistic daily task; in real devices the hardware or a library decodes these automatically, and any model can do it with a short script without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, error correction

Skill summary: Some codes add check bits to data so a single flipped bit can be found and fixed; it decodes such received codes, says which bit was flipped, if any, and gives the original data

Background (non-technical general description): Hamming codes are a classic error-correcting scheme from the 1950s that add extra check bits to data so a receiver can detect and fix a single flipped bit caused by noise. The (7,4) version protects four data bits with three check bits and is a standard exercise in networking and information-theory courses

## [ ] Task prompt

- Example: Homework check: we use Hamming(7,4) with the bits numbered 1 to 7 from the left, parity in positions 1, 2 and 4 and data in 3, 5, 6 and 7. The received words are 0110101, 0011001, 1000001 and 1110011. For each one, which bit was flipped, if any, and what are the four data bits?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone working with error-correcting codes can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Hamming(7,4) words
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It pins down which bit layout is used (parity in positions 1, 2 and 4) and the answer line format
- Could other common skills do it: No
  - Reason: Cases 2 to 5 do not state the bit layout, and another common layout puts the data first, so only the skill pins which one is meant

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flipped position and the data bits of every word, which is what the prompts ask. The expected values come from hamming.py, which tries each of the 16 codewords. The words are pasted in each verifier and match the attached files (checked for cases 2, 3 and 5). The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every word's line is compared exactly, in order
- Corner cases: None found; the words are all one bit or less from a codeword, and a flip in a parity bit (positions 1, 2, 4) leaves the data as received, which the codeword search handles

Feedback from human on verifiers:

TBA
