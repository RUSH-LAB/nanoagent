---
name: allocate-ipv4-subnets
description: Fits host-count requests into a base IPv4 CIDR block using aligned, largest-first subnet allocation. Use it when each request must receive a subnet inside one base network.
---

# Allocate ipv4 subnets

## Goal
Place every requested subnet inside the given base IPv4 CIDR block, choosing for each request the smallest subnet that provides enough usable host addresses.

## Determine required subnet size
- For each request, treat the requested number as the count of usable host addresses needed.
- A subnet's usable addresses are all addresses inside it except its network address and its broadcast address.
- Choose the smallest power-of-two subnet whose usable address count is at least the requested count.
- This determines that request's required block size.

## Process order
- Order all requests by required block size, from largest block to smallest.
- If two requests need the same block size, order them by their request identifier in ascending lexicographic order.

## Placement
- Treat IPv4 addresses as numeric values.
- The base network starts at its network address and ends at its broadcast address.
- A start address is aligned to a block size when that numeric value is divisible by the block size.
- Work through requests in the processing order above.
- For each request, place its subnet at the lowest start address inside the base network such that:
  - the start address is aligned to the subnet's required block size,
  - the entire subnet lies within the base network, and
  - it does not overlap any subnet already placed for an earlier request.
- If no such start address exists for a request, the overall allocation is infeasible and no partial placements are made.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of allocated, infeasible>",
  "allocations": [
    {
      "id": "<request id>",
      "cidr": "<allocated canonical subnet>",
      "usable_hosts": <a whole number: usable addresses in the allocated subnet>
    }
  ]
}
```

Its fields:

- `status` (one of `allocated`, `infeasible`): Whether every request fits
- `allocations` (list): Allocations sorted by request id, or empty if infeasible
  - `id` (text): Request id
  - `cidr` (text): Allocated canonical subnet
  - `usable_hosts` (whole number): Usable addresses in the allocated subnet

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
