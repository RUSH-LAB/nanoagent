---
name: simulate-dns-resolution
description: Resolve A and AAAA lookups against one authoritative DNS zone, following CNAME chains and reporting NXDOMAIN, NODATA and CNAME loops.
---

# Resolving lookups against a zone

You are given one authoritative zone (its origin and its A, AAAA and CNAME records) and a list of lookups, each a name and a type (A or AAAA). Answer every lookup from that zone alone; never query real DNS. Names are lowercase and absolute, ending in a dot; write them that way.

## Resolving one lookup

Start at the queried name and repeat:

1. If the current name has records of the requested type, the result is **ANSWER**: those records are the answer. A CNAME is never followed at a name that has the requested records.
2. Otherwise, if the current name has a CNAME, move to its target and go back to step 1.
3. Otherwise, if the current name owns at least one record of any type, the result is **NODATA**.
4. Otherwise the result is **NXDOMAIN**. A name exists only if it owns a record itself: a name that merely has records below it (say `eu.lab.test.` when only `db1.eu.lab.test.` has records) does not exist, and neither does the origin unless it owns records.

Keep track of the names visited in this lookup. If following a CNAME brings you back to a name already visited, stop: the result is **CNAME_LOOP**.

The **canonical name** is the last name examined: the name that held the answer (ANSWER), the existing name without the type (NODATA), the missing name (NXDOMAIN), or the name that repeated (CNAME_LOOP), which may be in the middle of the chain rather than where the lookup began.

## Ordering addresses

List the addresses of an ANSWER by numeric value, smallest first: an IPv4 address as a 32-bit number (so `192.0.2.2` before `192.0.2.10`), an IPv6 address as a 128-bit number (so `2001:db8::10` before `2001:db8::1:0`). Write each address exactly as the zone writes it. Other results have no addresses.

## The result

Save `resolutions.csv` with this header and one row per lookup, in the order the lookups were asked:

```
query,type,status,canonical_name,addresses
```

`query` and `type` are copied from the lookup, `status` is one of `ANSWER`, `NXDOMAIN`, `NODATA`, `CNAME_LOOP`, and `addresses` holds the ordered addresses separated by single spaces (empty unless the status is ANSWER).
