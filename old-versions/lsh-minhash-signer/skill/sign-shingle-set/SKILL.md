---
name: sign-shingle-set
description: Computes a MinHash signature for shingle sets using SHA-256 and the prime 2^61-1. Use it when asked for MinHash signatures from shingle strings.
---

# Sign shingle set

## Goal

Given a list of shingle strings, a requested number of hash functions, and a seed value, compute the MinHash signature of the shingle set.

## Fixed constants

- The modulus for all hash values is the Mersenne prime `p = 2^61 - 1`.
- Use exact integer arithmetic. Do not round any intermediate or final value.

## Shingle set

- Treat shingle strings as exact strings. If the same string appears more than once, it is one distinct shingle.
- Count the number of distinct shingle strings separately; this count is the number of different strings, not the number of hash functions and not the number of distinct integer codes.

## Shingle integer codes

For each distinct shingle string:

1. Encode it as UTF-8 bytes.
2. Compute the SHA-256 digest of those bytes.
3. Read the first 8 bytes of the digest as a big-endian unsigned integer.
4. Reduce that integer modulo `p`. This is the shingle's code `x`.

Use those codes as the set over which the per-hash minima are taken. If two different shingle strings happen to produce the same code, the code appears once in the minimum calculation, while the two strings are still counted as two distinct shingles.

## Per-hash coefficients

For each hash index `i` from `0` to one less than the requested number of hash functions:

- Compute `a_i`: form the literal string `a:<seed>:<i>`, using the provided seed and `i` as decimal integers. Take its SHA-256 digest, read the first 8 bytes as a big-endian unsigned integer, reduce modulo `p - 1`, then add `1`.
- Compute `b_i`: form the literal string `b:<seed>:<i>` similarly. Take its SHA-256 digest, read the first 8 bytes as a big-endian unsigned integer, reduce modulo `p`.

## Signature entries

For each hash index `i`, compute `h_i(x) = (a_i * x + b_i) mod p` for every distinct shingle code `x`. The signature entry for that hash function is the minimum of those results.

Keep the signature entries in the natural hash-function order: entry for index `0`, then index `1`, and so on. There must be exactly one entry per requested hash function. Do not sort, truncate, round, or alter any entry after finding it.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "signature": [
    <a whole number: integer>
  ],
  "prime": <a whole number: p, the modulus of every hash function>,
  "distinct_shingles": <a whole number: how many different shingle strings were hashed>
}
```

Its fields:

- `signature` (list): For each hash function i, the minimum of h_i(x) over the shingles' integer codes x
- `prime` (whole number): p, the modulus of every hash function
- `distinct_shingles` (whole number): How many different shingle strings were hashed
