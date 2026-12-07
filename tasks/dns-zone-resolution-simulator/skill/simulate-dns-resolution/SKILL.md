---
name: simulate-dns-resolution
description: Work out what A and AAAA lookups return from a BIND zone file alone, following CNAMEs, before the zone goes live.
---

# Resolve lookups against a zone file

The person gives a zone file in BIND format and a list of A or AAAA lookups. Answer from the file alone, as the zone's authoritative server would; never query the network.

## Reading the zone file

- `$ORIGIN` sets the origin for the lines after it, until the next `$ORIGIN`. `$TTL` sets the default TTL. Text after `;` is a comment, and parentheses let a record (usually the SOA) run over several lines.
- `@` means the current origin. A name that ends in a dot is absolute. A name without a trailing dot is relative and gets the current origin appended, and this holds for CNAME targets too: `www IN CNAME host.example.com` in the zone `example.com.` points to `host.example.com.example.com.`.
- A line that starts with a space or tab has no owner of its own: it belongs to the owner of the line before it.
- The TTL and the class (`IN`) may each be left out. Names compare without regard to case.

## Resolving one lookup

Start at the queried name and repeat:

1. If the name has records of the requested type, the result is `ANSWER`, with those addresses.
2. Otherwise, if the name has a CNAME, move to its target and go back to step 1.
3. Otherwise, if the name owns any record at all (of any type), the result is `NODATA`.
4. Otherwise the result is `NXDOMAIN`.

If following a CNAME reaches a name already visited in this lookup, stop: the result is `CNAME_LOOP`.

The canonical name is the last name reached: the name holding the answer (`ANSWER`), the name without that type (`NODATA`), the missing name (`NXDOMAIN`), or the name that came round again (`CNAME_LOOP`).

## Output format

End your reply with `<answer>`, then one line per lookup in the order asked, then `</answer>`, each on a line of its own.

Each line is the type, a space, the queried name as the person wrote it, a colon, a space, the status (`ANSWER`, `NODATA`, `NXDOMAIN` or `CNAME_LOOP`), a space and the canonical name, written lowercase without its trailing dot. For `ANSWER`, the addresses follow, each after a space, in numeric order, smallest first (IPv4 as 32-bit numbers, IPv6 as 128-bit numbers, so `10.0.0.9` comes before `10.0.0.10`), each written exactly as the zone file writes it. For example `A web.example.com: ANSWER lb.example.com 10.0.0.9 10.0.0.10`.
