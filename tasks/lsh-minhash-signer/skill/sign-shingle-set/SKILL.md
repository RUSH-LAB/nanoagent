---
name: sign-shingle-set
description: Compute the reference MinHash signature of a document's shingles under our dedup pipeline's scheme (SHA-256 codes, prime 2^61-1, seeded coefficients).
---

# MinHash signature of a shingle set

Our dedup pipeline signs each document's shingles with the scheme below. Given the shingles (a JSON array of strings, as the pipeline dumps them), the number of hash functions and the seed, compute the signature exactly. Use exact integer arithmetic throughout; a short Python script is the reliable way.

## The scheme

- **Prime.** Every hash is taken modulo `p = 2^61 - 1` (2305843009213693951).
- **Shingles are exact strings.** Case, spaces and accents all count: `"quick brown fox"` and `"quick brown fox "` are two different shingles. A string that appears more than once is one shingle.
- **Shingle code.** For each distinct shingle: SHA-256 of its UTF-8 bytes, the first 8 bytes of the digest read as a big-endian unsigned integer, modulo `p`. If two shingles share a code, the code counts once below.
- **Coefficients.** For hash index `i` from 0 to (number of hashes − 1): `a_i` is the SHA-256 of the text `a:<seed>:<i>` (decimal seed and i), first 8 bytes big-endian, modulo `p − 1`, plus 1; `b_i` is the same for `b:<seed>:<i>`, modulo `p`.
- **Signature.** Entry `i` is the minimum of `(a_i × x + b_i) mod p` over the shingle codes `x`, in index order 0, 1, 2, ...

## Output format

Say briefly how you computed it, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: first `Distinct shingles:` and the number of different shingle strings, then one line per hash function, `h<i>: <entry>` for i = 0, 1, ..., with each entry as a whole number.

```
<answer>
Distinct shingles: 3
h0: 1170420212712934187
h1: 45036996403331522
</answer>
```
