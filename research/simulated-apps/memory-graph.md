# Memory, a knowledge graph (the reference memory server): spec
Connector: src/memory/index.ts, github.com/modelcontextprotocol/servers at 27190e14 (@modelcontextprotocol/server-memory 2.2.4; Apache-2.0 and MIT). All 9 tools: create_entities, create_relations, add_observations, delete_entities, delete_observations, delete_relations, read_graph, search_nodes, open_nodes.
Rules: the server's own (exact matching, skipped, cascades, search as one piece of text). Ours: the text of an answer is its structuredContent; null and an empty entityTypes count as not given; no MCP resource.
```json
{"entities": [{"name": "Ann", "entityType": "person", "observations": ["likes tea"]}, {"name": "Kestrel", "entityType": "company", "observations": []}],
 "relations": [{"from": "Ann", "to": "Kestrel", "relationType": "works at"}]}
```
