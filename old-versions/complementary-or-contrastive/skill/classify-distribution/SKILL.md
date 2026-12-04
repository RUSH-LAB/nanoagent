---
name: classify-distribution
description: Finds whether two sounds are complementary or contrastive, returning minimal_pairs or predictions accordingly. Use for phoneme distribution tasks.
---

# Classify distribution

## Task

You are given shown words of an invented language with English glosses and syllable breaks, plus held-out words with one blank where one of the two target sounds belongs. The two target sounds are A and B. Decide whether A and B are in complementary or contrastive distribution, using the shown words. Glosses are irrelevant.

## Definitions

- Complementary distribution: A and B never occur in the same environment. One occurs in a predictable environment and the other occurs everywhere else; they are two pronunciations of one sound.
- Contrastive distribution: A and B can occur in the same environment, and swapping one for the other changes the word; they are separate sounds.
- Minimal pair: two shown words of the same length that differ only in that one has A where the other has B in exactly one position.

## Sound and syllable rules

- Every symbol in a word is exactly one sound; there are no multi-character sounds.
- Vowels are a, e, i, o, u; every other symbol is a consonant.
- A single consonant between vowels begins the next syllable: V.CV.
- Two consonants between vowels are split: VC.CV.
- Word boundaries are also syllable boundaries.
- A closed syllable ends in a consonant.
- If variant spellings occur, read modified letters as their plain base letters and apostrophe-like marks as glottal stops.

## Procedure

1. Syllabify every shown word using the rules above.
2. Compare shown words of the same length. If two differ only by A versus B in one position, the distribution is contrastive; use that pair as proof.
3. If no minimal pair exists, examine every occurrence of A and B in the shown words. For each occurrence, note its syllable, the sound immediately before it, the sound immediately after it, and whether that following sound ends its syllable.
4. Check whether one target sound has a predictable environment that the other never has. Use only these environment types:
   - before a sound from a set S
   - after a sound from a set S
   - word-initially
   - word-finally
   - before a sound from a set S that is word-final
   - before a sound from a set S that ends its syllable
   - in a closed syllable

   S is the set of sounds that makes the statement true for every occurrence of one target sound and false for every occurrence of the other.
5. If such an environment exists, the distribution is complementary. Apply the same environment to every held-out blank: if the blank is in that environment, fill it with the sound that has that environment; otherwise fill it with the other sound.
6. If no minimal pair exists, a complementary environment is present.

## Reporting

Return the result in the required fields only. If contrastive, report at least one minimal pair from the shown words as proof, and leave `predictions` as an empty list `[]`. If complementary, report the predicted sound for every held-out blank, once each, and leave `minimal_pairs` as an empty list `[]`. Write each sound as its plain symbol. Do not give the answer as a plain-language message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "distribution": "<one of complementary, contrastive>",
  "minimal_pairs": [
    {
      "first": "<a shown word>",
      "second": "<another shown word, the same as first except A for B in one position>"
    }
  ],
  "predictions": [
    {
      "blank_id": "<string>",
      "sound": "<the target sound that fills the blank>"
    }
  ]
}
```

Its fields:

- `distribution` (one of `complementary`, `contrastive`): complementary or contrastive
- `minimal_pairs` (list): Contrastive
  - `first` (text): A shown word
  - `second` (text): Another shown word, the same as first except A for B in one position
- `predictions` (list): Complementary
  - `blank_id` (text)
  - `sound` (text): The target sound that fills the blank

List `predictions` sorted by `blank_id`, A to Z (plain character order, as Python's sorted() gives).
