---
name: draw-secret-santa
description: Draw a Secret Santa or gift exchange that respects couples, households, last year's draw and requests, as one loop or any pairing, or show none exists.
---

# Drawing a Secret Santa

The person gives you the people in a gift exchange and who must not draw whom. Every person gives exactly one gift
and receives exactly one, and nobody draws themselves.

## Who may not draw whom

- **Couples** (partners, spouses, people dating): neither draws the other.
- **A household** (people who live together): nobody in it draws anyone else in it.
- **Last year's draw**: nobody draws the person they had last year. Only that direction: if Ben had Zoe last year,
  Ben may not draw Zoe, but Zoe may still draw Ben.
- **A request** ("Zoe asked not to get Jon"): only as stated, here Zoe may not draw Jon.

## One loop or any pairing

- When the exchange goes round in a chain (presents handed on in a circle, a reveal round the table), it must be
  **one loop**: following who gives to whom from anyone visits everyone once before coming back. Two or more smaller
  loops are not allowed, even if each is valid on its own. With two people, each giving to the other is one loop.
- Otherwise smaller loops are fine, two people may have each other.

## Finding it

Search with code: try the people with the fewest possible recipients first and backtrack. If you find an
assignment, that is an answer; any valid one is right. Answer impossible only when no assignment exists, which you
must establish by an exhaustive search (or a clear count: some group of givers who together may give to fewer
people than they are). When one loop is needed, an assignment of smaller loops does not count: if only those
exist, it is impossible.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per person, `<giver>:
<receiver>`, using the names as given, then `</answer>` on a line of its own:

```
<answer>
Ava: Ben
Ben: Cleo
Cleo: Ava
</answer>
```

If no valid assignment exists, the block holds the single line `Impossible`.
