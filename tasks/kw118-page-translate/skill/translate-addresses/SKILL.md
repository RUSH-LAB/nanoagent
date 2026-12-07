---
name: translate-addresses
description: Translate virtual addresses to physical addresses through a single-level page table, reporting address, page and protection faults.
---

# Translating addresses through a page table

You get a page size in bytes (1 KB or 1 KiB is 1024 bytes, 4 KiB is 4096), the number of virtual pages and physical frames, a page table, and a list of accesses in order, each a read or a write of a virtual byte address. The table may be told in words or come as a CSV (`page`, `valid` 1 or 0, `frame`, `writable` 1 or 0). A trace file has one access per line, `R` or `W` then the address, in hex (`0x...`) or decimal. A page that is "not present", "not valid" or "swapped out" is not resident; a page with no entry at all counts the same way. Frames are numbered from 0, and two pages may map to the same frame.

## Each access

Check in this order, and stop at the first that applies:

1. **Address fault**: the address is outside `0` to `page size × virtual pages − 1`. The size of physical memory plays no part.
2. **Page fault**: the page (address ÷ page size, rounded down) has no entry or is not resident. This comes before protection: a write to a non-resident read-only page is a page fault.
3. **Protection fault**: the access is a write and the page is not writable. Reading a read-only page is fine.
4. Otherwise it is **ok**, and the physical address is `frame × page size + (address mod page size)`.

Nothing changes as you go: no page is loaded on a fault, and there is no TLB.

## Output format

End your reply with the results inside `<answer>` and `</answer>`, one line per access in the order given, numbered from 1: `N. ok P` with the physical address P in decimal (even when the addresses were given in hex), or `N. address fault`, `N. page fault` or `N. protection fault`. For example `1. ok 8` and `2. page fault`. Nothing else goes inside the block.
