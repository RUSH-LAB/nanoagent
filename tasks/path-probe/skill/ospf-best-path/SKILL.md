---
name: ospf-best-path
description: Work out the path OSPF picks between two routers, and its total cost, from the network documentation's topology export of links and their OSPF costs.
---

# Find the OSPF best path

## The topology export

The network documentation exports one row per link: `Side A`, `Interface A`, `Side B`, `Interface B` and `OSPF cost`. A link carries traffic both ways at the cost given. A link the person says is down (for maintenance, a fault) carries nothing: leave it out.

## The best path

OSPF sends traffic over the path with the lowest total cost: the sum of the OSPF costs of the links it crosses. That is the lowest total, not the fewest hops, and not the cheapest next link at each router: a cheap first link can lead somewhere that costs more overall. Search the whole topology, as Dijkstra's algorithm (OSPF's SPF calculation) does.

When two or more paths tie for the lowest cost, OSPF uses them all (equal-cost multipath): name any one of them.

## Output format

End your reply with `<answer>`, then the answer lines, then `</answer>`, each on a line of its own:

```
<answer>
Path: <source router> > <router> > ... > <destination router>
Cost: <total OSPF cost>
</answer>
```

The path names every router from source to destination, as the export spells them, separated by ` > `.
