---
name: decode-ipv4-header
description: Decode the IPv4 header of one packet, from a raw-IP pcap capture or a pasted hex stream, check it is well formed, and verify its header checksum.
---

# Decode an IPv4 header

## The packet's bytes

- A pasted hex stream (Wireshark's "Copy as Hex Stream"): each pair of hex digits is one byte, in order. Anything that is not whole pairs of hex digits is an error: `hex`.
- A pcap file: the bytes captured of its first packet. These captures are of raw IP (link type 101, as tcpdump writes on a tun interface), so the captured bytes begin with the IPv4 header. Use only the bytes the capture holds (the record's captured length): a capture taken with a small snap length holds only the start of the packet.

## Checks, in order

The first that fails is the error, and nothing else is reported:

1. Fewer than 20 bytes: `truncated`.
2. The version (the high 4 bits of byte 0) is not 4: `version`.
3. The IHL (the low 4 bits of byte 0, the header length in 32-bit words) is less than 5: `ihl`.
4. Fewer bytes than the header length (IHL × 4): `truncated`.
5. The total length (bytes 2-3) is less than the header length, or is not the number of bytes there are: `length`.
6. The reserved flag (the top bit of byte 6) is set: `reserved_flag`.

## Fields

- Version, IHL (in 32-bit words, as written).
- Total length: bytes 2-3. Identification: bytes 4-5.
- Bytes 6-7 as one 16-bit number: the flags are its top 3 bits (0 to 7: 2 is Don't Fragment, 1 is More Fragments), the fragment offset its low 13 bits, as written (in 8-byte blocks, not multiplied out).
- TTL: byte 8. Protocol: byte 9, as a number.
- Source: bytes 12-15, destination: bytes 16-19, in dotted decimal.

All 16-bit numbers are big-endian.

## The checksum

Add up the whole header, IHL × 4 bytes including any options, as 16-bit big-endian words, folding each carry out of the top back into the bottom (end-around carry). The checksum is valid when the sum is 0xFFFF.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own. For a packet that fails a check, the only line is `Error: <code>`. Otherwise the lines are, in this order:

```
<answer>
Error: none
Version: 4
IHL: <number>
Total length: <number>
Identification: <number>
Flags: <number>
Fragment offset: <number>
TTL: <number>
Protocol: <number>
Source: <a.b.c.d>
Destination: <a.b.c.d>
Checksum: valid | invalid
</answer>
```

Numbers are in decimal.
