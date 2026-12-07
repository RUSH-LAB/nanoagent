---
name: plan-subnets
description: Lay out IPv4 subnets for a list of host requirements inside a base CIDR block, largest first with aligned blocks, or say that they do not fit.
---

# Plan IPv4 subnets inside a base block

We carve every request out of the base block the same way, so plans are reproducible and reviewable.

## Size of each subnet

Each subnet is the smallest power-of-two block whose usable addresses cover the hosts asked for. Usable addresses are the block size minus 2, since the network and broadcast addresses can't be assigned. The smallest block is 4 addresses (a /30), even for one or two hosts: we never use /31 or /32. No spare addresses are added for a gateway or growth; the host count is what is asked.

| Hosts asked | Block | Prefix | Usable |
|---|---|---|---|
| 1-2 | 4 | /30 | 2 |
| 3-6 | 8 | /29 | 6 |
| 7-14 | 16 | /28 | 14 |
| 15-30 | 32 | /27 | 30 |
| 31-62 | 64 | /26 | 62 |
| 63-126 | 128 | /25 | 126 |
| 127-254 | 256 | /24 | 254 |
| 255-510 | 512 | /23 | 510 |

## Placement

1. Sort the requests by block size, largest first. Requests of equal size go in alphabetical order of their names, whatever order they were listed in.
2. Start at the base block's network address. For each request in that order, move forward to the next address that is a multiple of its block size, and place the subnet there.
3. If any subnet would run past the end of the base block, the plan does not fit: give no partial plan.

## Output format

End your reply with the plan inside `<answer>` and `</answer>`, one line per subnet in alphabetical order of name:

```
api: 10.20.30.0/26, 62 usable
db: 10.20.30.64/28, 14 usable
```

Each line is the name, a colon, the subnet in CIDR notation, a comma and its usable address count followed by `usable`. If the requests don't fit, the block holds the single line `does not fit`. Nothing else goes inside the block.
