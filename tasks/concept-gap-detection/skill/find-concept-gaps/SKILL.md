---
name: find-concept-gaps
description: Find research gaps in a set of OpenAlex papers, pairs of popular keywords that are close in meaning but rarely tagged on the same paper.
---

# Find research gaps between keywords

A research gap is a pair of keywords that are each well studied and close in meaning, yet rarely studied together.
The input is one or more OpenAlex works files in JSON Lines, one work per line as the OpenAlex API gives it: its `id`
and its `keywords`, a list of objects whose `display_name` is the keyword. When there are several files, take them
together as one set of papers; a work that appears more than once (the same `id`) counts once. A keyword's papers are
the works that list it among their keywords, whatever its score. The person gives three settings: the fewest papers a
keyword needs, the least cosine similarity that counts as close, and the most paper overlap (Jaccard) that counts as
rare.

## Meaning

A keyword's meaning is its embedding by WordLlama, the model that the `wordllama` package installed in your Python
ships with. Embed each keyword's `display_name` exactly as OpenAlex writes it. Load the model offline like this,
since the package carries its weights and tokenizer and would otherwise try to download the tokenizer:

```python
from pathlib import Path

import wordllama

model = wordllama.WordLlama.load(cache_dir=Path(wordllama.__file__).parent, disable_download=True)
vectors = model.embed(names)  # one row per name, in the order given
```

The cosine of two keywords is the dot product of their vectors divided by the product of their lengths.

## The rules

1. **Well covered**: a keyword counts only if at least the given number of papers list it.
2. **Close in meaning**: two well-covered keywords are close when their cosine is at least the cosine setting.
3. **Not nested**: a pair is left out when one name sits inside the other as whole words, such as `translation` and
   `machine translation`, because one keyword is then a kind of the other. Compare names after normalizing each:
   lowercase it, turn every character other than `a`-`z` and `0`-`9` into a space, split into words, and drop a
   final `s` from any word longer than 3 characters unless the word ends in `ss`, `us` or `is`. One name is nested
   in the other when its normalized words appear, in order and side by side, among the other's normalized words.
   So `knowledge graphs` is nested in `knowledge graph embedding`, and `speech translation` in
   `speech-to-speech translation`.
4. **Rarely together**: for the papers `A` and `B` of the two keywords, the Jaccard similarity is the number of
   papers in both divided by the number of papers in either. The pair is a gap when that is at most the Jaccard
   setting. Decide this exactly, as a fraction: a Jaccard exactly at the setting counts.

A gap is a pair of two different keywords that meets rules 1, 2 and 4 and is not left out by rule 3.

## Output format

End your reply with `<answer>` on a line of its own, then one line per gap, then `</answer>` on a line of its own.
Each line is the two keywords exactly as OpenAlex writes them, joined by ` | `, the name that sorts first on the
left. Sort the lines. Sort in plain character order, as Python sorts strings, which puts capital letters before lower
case. For example:

```
<answer>
active learning | curriculum learning
dependency parsing | semantic role labeling
</answer>
```

When there is no gap, the only line is `none`.
