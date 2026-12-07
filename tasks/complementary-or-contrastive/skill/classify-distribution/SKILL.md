---
name: classify-distribution
description: Decide whether two sounds in a phonology data set are in contrastive or complementary distribution, and fill in held-out words.
---

# Contrastive or complementary distribution

A phonology problem gives words of a language (with English glosses, which never matter), two target sounds A and B, and usually some held-out words, each with one `_` where A or B belongs. Decide from the shown words whether A and B are contrastive or in complementary distribution; if complementary, fill in every held-out word.

## Sounds and syllables

- Every symbol of a word is one sound; there are no two-symbol sounds.
- The vowels are a, e, i, o, u; every other symbol is a consonant.
- Syllables: a single consonant between vowels starts the next syllable (V.CV); two consonants between vowels are split (VC.CV). Exactly: a vowel ends its syllable when the next sound is a vowel, or when one consonant and then a vowel follow it; a consonant ends its syllable when the next sound is a consonant; the last sound of a word always ends its syllable.
- A closed syllable is one that ends in a consonant.

## 1. Look for a minimal pair

A minimal pair is two shown words of the same length that are identical except that one has A where the other has B, in exactly one position. If there is one, A and B are **contrastive**, and that pair proves it.

## 2. Otherwise, find the environment

With no minimal pair, A and B are in **complementary distribution**: one of them occurs in an environment, the other everywhere else. Only these environments are possible, where S is a set of sounds:

- before a sound in S (a target at the end of the word is before no sound);
- after a sound in S (a target at the start of the word is after no sound);
- word-initially;
- word-finally;
- before a sound in S that is the last sound of the word;
- before a sound in S that ends its syllable;
- in a closed syllable.

The environment must hold for every occurrence of one target in the shown words and for no occurrence of the other. Check each occurrence of A and B: the sound before it, the sound after it, whether that next sound ends its syllable or the word, and whether its own syllable is closed.

## 3. Fill in the held-out words

Put the target that has the environment in every blank that is in that environment, and the other target in every other blank.

## Output format

End your reply with `<answer>` on a line of its own, then the lines below, then `</answer>` on a line of its own.

- Contrastive: `Distribution: contrastive`, then `Minimal pair: <word> <word>` with one minimal pair of shown words.
- Complementary: `Distribution: complementary`, then one line per held-out word, in the order the problem gives them, each the whole word with its blank filled in.

For example:

```
<answer>
Distribution: complementary
tapes
lesu
</answer>
```
