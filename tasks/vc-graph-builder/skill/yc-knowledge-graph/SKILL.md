---
name: yc-knowledge-graph
description: Build the edge list of the fund's knowledge graph for named YC companies from the YC directory export, linking each to its batch, location and industry tags, and competitors to each other.
---

# The knowledge graph's edges for YC companies

An analyst attaches the YC directory export, a CSV with `Name`, `Batch` (`Winter 2012`, `Summer 2013`), `Location`, `Industries` and `Tagline`, and names the companies to put in the graph, in an order. Work only from the export, and only with the companies they name.

## Edges

For each named company, in the analyst's order:

- `IN_BATCH` to its batch, as the export writes it (`Summer 2012`).
- `LOCATED_IN` to its whole location, as the export writes it (`San Francisco, CA, USA`).
- `IN_INDUSTRY` to **each** of its industry tags. `Industries` separates tags with `; `. Tags can contain commas (`Travel, Leisure and Tourism`), so split only on the semicolons.

Then the competition edges between the named companies:

- Two companies compete when **both** have a second tag, their sub-industry, and it is the **same** tag. Sharing only the first tag (both `B2B`) is not competition, and a company with a single tag competes with no one.
- Write each pair **once**, from the company the analyst named **earlier** to the one named later: `COMPETES_WITH`. Never write it back the other way.

Write each edge only once.

## Output format

Explain briefly, then end the reply with `<answer>`, one edge per line as `source | RELATION | target`, and `</answer>`, each on a line of its own. A company is written by its name as the export spells it. For example, for Lucira Health then BillionToOne:

```
<answer>
Lucira Health | IN_BATCH | Winter 2015
Lucira Health | LOCATED_IN | Emeryville, CA, USA
Lucira Health | IN_INDUSTRY | Healthcare
Lucira Health | IN_INDUSTRY | Diagnostics
BillionToOne | IN_BATCH | Summer 2017
BillionToOne | LOCATED_IN | San Francisco, CA, USA
BillionToOne | IN_INDUSTRY | Healthcare
BillionToOne | IN_INDUSTRY | Diagnostics
Lucira Health | COMPETES_WITH | BillionToOne
</answer>
```
