---
name: find-peers
description: Finds YC companies that share a batch, location, or industry with a given company, optionally filtering by an industry tag. Use when asked to find peers of a YC company in a knowledge graph.
---

# Find peers

## Task

You are given one YC company from a fixed knowledge graph and one relation: IN_BATCH, LOCATED_IN or IN_INDUSTRY. Find every other YC company in the graph that shares at least one node of that relation with the given company: its batch for IN_BATCH, its location for LOCATED_IN, or any of its industries for IN_INDUSTRY. Nodes of the other two relations are ignored. If an industry tag is also supplied, keep only the peer companies that have that industry tag.

Work from the data in the message. You may use a shell or Python to compute the result.

## Graph shape

- Each company is a node whose id is `company:<slug>`; its display name is the company name as written in the case data.
- Each company has exactly one batch, exactly one location, and one or two industries.
- A company is connected to its batch node `batch:<slugified batch>` by an IN_BATCH edge, its location node `location:<slugified location>` by a LOCATED_IN edge, and each of its industry nodes `industry:<slugified industry tag>` by an IN_INDUSTRY edge.
- Treat edges as undirected: from a company you can reach its batch, location, and industry nodes; from any of those nodes you can reach every company attached to it.

## Procedure

1. Start at the given company node.
2. Collect only the node ids it reaches by the given relation: its batch node for IN_BATCH, its location node for LOCATED_IN, or all of its industry nodes for IN_INDUSTRY.
3. Find every company attached to any of those collected node ids. Exclude the given company itself.
4. If an industry tag is supplied, compute `industry:<slugified tag>` and keep only the companies from step 3 that are also attached to that industry node. If no industry tag is supplied, keep all companies from step 3.
5. For each kept peer company, list every collected node id that both the peer company and the given company are attached to.

A peer company appears only once, no matter how many shared nodes it has. The supplied industry tag may be any industry; it does not have to be one of the given company's own industries. The industry filter does not change the shared-node list: for a kept peer, list every shared node id, including the filtered industry node if it happens to be shared.

## Slugify

To slugify text: lowercase it, replace every run of characters that are not lowercase letters or digits with a single hyphen, and remove any leading or trailing hyphens.

## Ordering and exactness

- Use display names exactly as supplied.
- Form node ids with the slugify rule and the `company:`, `batch:`, `location:`, and `industry:` prefixes.
- Sort shared node ids in ascending text order.
- Sort peer companies by their company node id in ascending text order.
- The number of peers is the number of companies in the peer list, not the number of shared nodes.
- If no other company qualifies, the peer list is empty and the number of peers is 0.
- Do not include the starting company in the peer list.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "start": "<the starting company's node id>",
  "peers": [
    {
      "id": "<the peer's company node id>",
      "name": "<the peer's name>",
      "via": [
        "<string>"
      ]
    }
  ],
  "count": <a whole number: how many peers>
}
```

Its fields:

- `start` (text): The starting company's node id
- `peers` (list): Every peer, sorted by id; [] for none
  - `id` (text): The peer's company node id
  - `name` (text): The peer's name
  - `via` (list): Every node id the peer shares with the starting company by the relation, sorted
- `count` (whole number): How many peers
