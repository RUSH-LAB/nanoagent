---
name: classify-distribution
description: Decide whether two sounds in a phonology data set are contrastive or in complementary distribution, state the environment, and fill in held-out words.
---

# Contrastive or complementary distribution

A phonology problem gives words of a language in IPA, each with an English gloss (the glosses never matter), two target sounds A and B, and often some held-out words, each with one `_` where A or B belongs. Decide from the shown words alone whether A and B are contrastive or in complementary distribution; if complementary, state the environment and fill in every held-out word.

## Sounds

A sound is one IPA letter together with every diacritic and modifier letter written after it: `pʰ`, `aː`, `t̪` and `uː` are each one sound, so `pʰəl` has three sounds and `uː` is a different sound from `u`. Count and compare words sound by sound, never letter by letter.

## 1. Look for a minimal pair

A minimal pair is two shown words with the same number of sounds that are identical except in exactly one position, where one has A and the other B. If there is one, A and B are **contrastive**, and that pair proves it. Words that differ in anything else as well (a vowel's length, say) are only a near-minimal pair, which proves nothing here.

## 2. Otherwise, find the environment

With no minimal pair, A and B are in **complementary distribution**: one of them occurs only in an environment, the other everywhere else. These are the environments a course problem uses, where S is a set of sounds:

- before a sound in S; a target at the end of the word is before no sound, so no S covers it;
- after a sound in S; a target at the start of the word is after no sound, so no S covers it;
- word-initially;
- word-finally.

The environment must hold for every occurrence of one target in the shown words and for no occurrence of the other. For "before", S must hold every sound that comes right after that target in the shown words and none that comes right after the other target; for "after", likewise with the sounds right before them. Beyond that S is yours to choose: S may name all the vowels a e i o u even if no shown word has the target before o, as long as no shown word has the other target before o. Write S out sound by sound, never as a class name like "vowels". A target found at the end of a shown word can't be the one that is "before" S, and one found at the start of a shown word can't be the one that is "after" S.

## 3. Fill in the held-out words

Put the target that has the environment in every blank that is in it, and the other target in every other blank.

## Output format

End your reply with `<answer>` on a line of its own, then the lines below, then `</answer>` on a line of its own. Write the sounds and words exactly as the problem writes them.

- Contrastive: `Distribution: contrastive`, then `Minimal pair: <word> <word>` with one minimal pair of shown words.
- Complementary: `Distribution: complementary`, then `Environment: <target> <environment>`, then one line per held-out word, in the order the problem gives them, each the whole word with its blank filled in. `<environment>` is `before` or `after` followed by the sounds of S, separated by spaces, in any order, or `word-initially` or `word-finally`. If more than one environment fits the shown words, give any one of them.

For example:

```
<answer>
Distribution: complementary
Environment: ʃ before i
ʃiro
mɯʃi
</answer>
```
