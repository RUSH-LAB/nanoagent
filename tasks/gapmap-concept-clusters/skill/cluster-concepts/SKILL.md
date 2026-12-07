---
name: cluster-concepts
description: Group research concepts into clusters from GapMap's similarity scores at a cutoff, linking concepts through chains of similar pairs.
---

# Cluster concepts by similarity

A researcher gives you their list of concepts (`concepts.txt`, one per line) and the similar pairs GapMap found among them (`similar_pairs.csv`: `concept_a`, `concept_b` and an integer `similarity` from 0 to 100), and names a similarity cutoff. Group the concepts into clusters.

## The rules

1. **Kept pairs.** A pair is kept when its similarity is at or above the cutoff: a score equal to the cutoff counts.
2. **Self-pairs** (a concept paired with itself) are ignored.
3. **Repeated pairs.** A pair may be listed more than once, in either order; it is linked if any one of its listings is kept.
4. **Clusters** are the groups linked by chains of kept pairs: if A is linked to B and B to C, then A, B and C are one cluster even when A and C are not linked directly. A concept with no kept pair is a cluster of its own. Every concept on the list is in exactly one cluster.

## Output format

Give the clusters in a sentence or two, then end your reply with `<answer>` on a line of its own, then one line per cluster, single-concept clusters included, holding its concepts exactly as `concepts.txt` writes them, separated by `, `, then `</answer>` on a line of its own. The order of the lines and of the concepts within a line does not matter. For example:

```
<answer>
cnn, convolution
rnn
</answer>
```
