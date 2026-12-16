# [ ] complementary-or-contrastive

**Decision: Revise. The words are random letters from made-up languages, generated so the code can compute the answer, so no real homework looks like this. Rebuild it on real words from real languages, the way linguistics courses set it (for example Korean l and r, Spanish d and the soft d, or Japanese s and sh), and keep the verifier's check that the shown words decide every gap**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, phonology

Difficulty: TBA
  - Reason: TBA

Skill summary: It solves a common linguistics homework problem: given a list of words from a language and two sounds, it decides whether swapping the two sounds can turn one word into a different word (like p and b in "pat" and "bat"), or whether the two sounds never compete because each only shows up in its own fixed spot in a word; in the second case it also fills in which sound goes in some words with a gap

Background (non-technical general description): Linguistics students learn how the sounds of a language work. In English, "pat" and "bat" are different words, so p and b are two separate sounds to an English speaker. But the p in "pin" comes with a puff of air and the p in "spin" does not: English speakers hear them as the same p, because each one only appears in its own place (the puffed one at the start of a word, the plain one after s). Homework gives a list of words, each with its English meaning, and asks which of these two cases a pair of sounds is, and then asks to fill in the right sound in a few new words. Every intro linguistics course sets problems like this

## [ ] Task prompt

- Example: Can you help me with this phonology problem? It's about ʃ and s in a made-up language: I have to say whether they're contrastive or in complementary distribution, and if they're complementary, fill in the missing sound in some extra words. The words are guʔho 'star', melŋahqu 'ear', gehʃe 'cup', ŋasreŋ 'mat', ŋeʔiʔosos 'bowl', himsa 'blood', huʃi 'nose', lesul 'bird', sosoŋa 'song', ʃisor 'island', hunŋim 'water', ʔurasasʔa 'net', suŋoŋgalqer 'hill', ŋaʃenos 'tower', nehoshehʔo 'smoke', ʔiʔoʔa 'door', ʔesŋigso 'snake', laŋŋeʔras 'valley', soguhru 'milk', sosqeŋo 'cloud', higalsah 'horse', hegasamnu 'meat', sarallir 'road', soruqu 'goat', riqomoma 'garden', qunraʃigos 'sun', munnehiŋ 'leaf', roraru 'child', lirʃis 'fire', ŋiqmuq 'belt'. The words with a gap to fill are _imnaŋeŋ 'pot', qoʔahha_eʔ 'river', _uʔhe 'village', ŋelhe_e 'rain', qih_u 'tongue', nanumu_ʔa 'eye', _eŋunŋagmo 'skin', _equri 'name'.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill only allows a fixed list of environments and its own way of splitting syllables, which is how this course's problems are set
    - Why bundle: Any linguistics student can use it, and it can work together with other phonology skills
- Unique and specific to the task prompt: No
  - Reason: It works for any problem of this kind, whatever the sounds
- Reasonable: No
  - Reason: The problem is real homework, but the words are random letters from made-up languages, so the data is not realistic
- Why this specific skill: The answer depends on the skill's own list of environments and its syllable rule
- Could other common skills do it: No
  - Reason: The textbook idea is common, but which environments count and how syllables are split are only in the skill, and the held-out words depend on them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the distribution and the filled words the prompt asks for. The expected answer is computed by the solver in rules.py and phonology.py from the words read out of the prompt or the problem set, not pasted. The two answer shapes are stated in the skill
- Too vague, what it would miss: Not too vague; the filled words are compared exactly and a minimal pair is checked against all real pairs of the shown words. It does not check an environment statement, which the skill does not ask for
- Corner cases: None found; any minimal pair is accepted in either order, as the skill says one pair is enough

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #68 (TheMissingPower, ll151): Add ca-overtime-payroll and whs-handicap-index
- Merged: no: the PR is one commit across five tasks and cannot be merged in part. Its complementary-or-contrastive cases 006-010 are built from the submission's made-up-language word sets, which the staff Revise decision replaces with real languages, and against the solver the staff rebuilt after the PR's base (47d2a858e, 7cf3bca14): on a trial merge all five fail to compute EXPECTED (verifier_006.py: phonology.solve(*WORDS, "k", "q") raises "ValueError: too many values to unpack (expected 2)", the same in 007-010). It also changes shortest-path-grid (unreasonable/, Drop) and word-ladder (visual-game/, Drop) without addressing their drop reasons. On the same trial merge the 10-case check passes for ca-overtime-payroll, whs-handicap-index, shortest-path-grid and word-ladder.
- What changed: cases 006-010 added (use-cases/006-010.json, files for 007, 008 and 010, verifier_006-010.py): 006 k and q in pasted words, q after some vowels; 007 t and ʔ from a worksheet, ʔ word-finally; 008 o and u from a quiz, turning on syllables; 009 d and l in pasted words, d word-initially; 010 k and q in the last of three problems, contrastive. The words are from made-up languages (for example susillodki 'grass', ŋaqu 'seed'). No change to the skill or solver.
- Review points it touches: Decision (Revise: rebuild on real words from real languages): not addressed by the new cases, which are made-up languages; the staff rebuild on Korean, Spanish, Hindi, German and Japanese already on this branch is not changed by the PR. Verifier: the new verifiers call the pre-rebuild solver interface and fail on this branch.
- Your update:
