---
name: ipv4-header
description: Decodes an IPv4 datagram from hexadecimal, validates header fields and checksum, and writes result.json. Use when asked to compute and save an IPv4-header result.
---

# Ipv4 header

## Task

You are given one complete IPv4 datagram as a hexadecimal string. Decode it, apply the checks below in order, and write the computed result to `result.json`. You may use a shell, Python, or any other tools you have. Never invent values; compute them from the supplied data.

## Input decoding

- Remove all ASCII whitespace from the supplied string.
- The remaining characters must be hexadecimal digits.
- Each pair of hex digits is one byte, in network byte order.
- The first pair of digits is byte 0.

## Structural checks

Apply these checks in this exact order and stop at the first failure.

1. If the cleaned input is not valid hex, or has an odd number of hex digits, the error is `hex`.
2. If the decoded datagram has fewer than 20 bytes, the error is `truncated`.
3. If the high nibble of byte 0 is not 4, the error is `version`.
4. If the low nibble of byte 0, in units of 4 bytes, is below 5, the error is `ihl`.
5. If that value times 4 is greater than the number of bytes in the decoded datagram, the error is `truncated`.
6. Let the total length be the 16-bit value in bytes 2-3. If it is less than the header length, or if it is not equal to the actual number of bytes in the decoded datagram, the error is `length`.
7. If the most significant bit of the 16-bit value in bytes 6-7 is 1, the error is `reserved_flag`.

## Failure result

If any structural check fails:

- Set `error` to the exact error string from the failed check.
- Set all numeric result fields to 0.
- Set the source and destination to empty strings.
- Set `checksum_valid` to false.

Do not compute the checksum for an invalid packet.

## Parsing a valid header

If all structural checks pass:

- `version`: high nibble of byte 0; for a valid packet this is 4.
- `ihl`: low nibble of byte 0, in units of 4 bytes.
- `total_length`: 16-bit value in bytes 2-3.
- `identification`: 16-bit value in bytes 4-5.
- `flags`: top 3 bits of the 16-bit value in bytes 6-7.
- `fragment_offset`: low 13 bits of the same 16-bit value in bytes 6-7.
- `ttl`: byte 8.
- `protocol`: byte 9.
- `source`: bytes 12-15 as dotted decimal.
- `destination`: bytes 16-19 as dotted decimal.
- `error`: empty string.

## Checksum calculation

- The header is the first `ihl * 4` bytes, including any option bytes.
- Treat those bytes as a sequence of 16-bit big-endian words.
- Sum the words with end-around carry: whenever a sum exceeds 65535, add the carry back into the low 16 bits until the value fits in 16 bits.
- Set `checksum_valid` to true exactly when the final folded sum is 65535 (0xFFFF); otherwise set it to false.

## Output file

- Write `result.json` in your working directory.
- It must contain exactly one JSON object with these keys:
  - `error`: string
  - `version`: whole number
  - `ihl`: whole number
  - `total_length`: whole number
  - `identification`: whole number
  - `flags`: whole number
  - `fragment_offset`: whole number
  - `ttl`: whole number
  - `protocol`: whole number
  - `source`: string
  - `destination`: string
  - `checksum_valid`: true or false
- Values must be exactly the computed result. Key order in the JSON object is not meaningful.
- Do not include extra keys or values.
- No other file is needed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "result": {
    "error": "<error>",
    "version": <a whole number: version>,
    "ihl": <a whole number: ihl>,
    "total_length": <a whole number: total length>,
    "identification": <a whole number: identification>,
    "flags": <a whole number: flags>,
    "fragment_offset": <a whole number: fragment offset>,
    "ttl": <a whole number: ttl>,
    "protocol": <a whole number: protocol>,
    "source": "<source>",
    "destination": "<destination>",
    "checksum_valid": <true or false: checksum valid>
  }
}
```

Its fields:

- `path` (text): the path of the result file you wrote, relative to your working directory: `result.json`
- `result` (object): exactly the same object you wrote to `result.json`
  - `error` (text): error
  - `version` (whole number): version
  - `ihl` (whole number): ihl
  - `total_length` (whole number): total length
  - `identification` (whole number): identification
  - `flags` (whole number): flags
  - `fragment_offset` (whole number): fragment offset
  - `ttl` (whole number): ttl
  - `protocol` (whole number): protocol
  - `source` (text): source
  - `destination` (text): destination
  - `checksum_valid` (true or false): checksum valid
