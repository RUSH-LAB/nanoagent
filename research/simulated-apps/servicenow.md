# ServiceNow app: specification

Written 25 December 2026 from an open-source connector's source, ServiceNow's documentation and, where that is silent, posts on ServiceNow's own community site. Nobody signed in, and nothing from the connector was run.

**Connector:** `echelon-ai-labs/servicenow-mcp` 0.1.0, commit `0625060` (3 October 2025), MIT. `apps/servicenow/connector.json` is made from its source by a script that reads it as text.

| Question | Answer |
|---|---|
| Why not ServiceNow's own MCP server? | It runs on a customer's instance and needs OAuth there; its public page gives examples of tools, no schemas [MCP] |
| Why this one? | The most starred (308) with a licence that allows copying. NowAIKit has more stars (356) but is under the Elastic License 2.0. The other candidates have 79 stars or fewer. Echelon's Python package itself is little downloaded (163 last month) and its last code commit is from October 2025 |

## Tools: 19 of its 82

- **Tickets (6):** `create_incident`, `update_incident`, `add_comment`, `resolve_incident`, `list_incidents`, `get_incident_by_number`
- **Knowledge (7):** `list_knowledge_bases`, `list_categories`, `list_articles`, `get_article`, `create_article`, `update_article`, `publish_article`
- **People (3):** `get_user`, `list_users`, `list_groups`
- **Catalog, reading only (3):** `list_catalog_items`, `get_catalog_item`, `list_catalog_categories`

Left out: changes, workflows, changesets, scripts, agile projects, logs, building the catalog, making users, groups, knowledge bases and categories, and `list_tool_packages`.

## What of the benchmarks it cannot do

| Benchmark | Covered | Not covered |
|---|---|---|
| Claw-Eval helpdesk | list, read, change priority and category, assign, close | tags; a date filter; the reporter, who is not in what the connector returns |
| Claw-Eval knowledge base | search, read, change | ranking by any matching word |
| DTap customer service desk | cases as incidents, notes, state, customers as users, products as catalog items, guidelines as articles | **orders, shipments, cancelling, address and payment changes, refunds, returns, exchanges, store credit, subscriptions, handing over to a person, reading a case's notes** |

The connector has no tool for money or orders. A desk task that must refund or credit needs another app (for example PayPal).

## Rules

1. Priority is calculated from impact and urgency, by the nine base rules; the field is read-only [PRIO].
2. States: New, In Progress, On Hold, Resolved, Closed, Canceled [STATE], numbered 1, 2, 3, 6, 7, 8. The connector's code writes 6 for Resolved; a community post gives 1, 6 and 7; the connector's guide gives 1, 2 and 3 (and wrong numbers for the rest). 8 is not documented.
3. Resolved and Closed need a resolution code and notes: the base data policy "Make close info mandatory when resolved or closed" [C-CLOSE].
4. Assigning a New incident makes it In Progress: the base business rule "Incident State Active on Assignment" [C-ASSIGN].
5. A closed or canceled incident cannot be changed [C-ACL].
6. A search is LIKE: the whole phrase, anywhere in the value [OPS]. It is not ranked. Two fields joined by `^OR` are one condition beside the others [C-OR].
7. Dates are kept in UTC; a display value is in the person's zone [TABLE]. Offset starts at 0 [TABLE].
8. "Instant Publish" publishes without approval; a retired article can be published again [KNOW].

## Data a case supplies

```json
{
  "instance": "https://example.service-now.com",
  "user": "<sys_id of the person whose account it is>",
  "zone": "America/Chicago",
  "users": [{"sys_id": "<32 hex>", "user_name": "ana.ruiz", "name": "Ana Ruiz", "email": "ana.ruiz@example.com", "title": "Service desk analyst", "department": "IT", "active": true}],
  "groups": [{"sys_id": "<32 hex>", "name": "Service Desk", "active": true}],
  "categories": {"Network": ["VPN", "Wireless"], "Software": ["Email"]},
  "resolution_codes": ["Solution provided", "Duplicate"],
  "incidents": [{"sys_id": "<32 hex>", "number": "INC0010001", "short_description": "VPN drops every hour", "description": "", "state": 1, "impact": 2, "urgency": 1, "category": "Network", "subcategory": "VPN", "caller": "<user>", "created": "{{-2d}} 14:05:00", "updated": "{{-2d}} 14:05:00", "journal": []}],
  "knowledge_bases": [{"sys_id": "<32 hex>", "title": "IT", "active": true, "created": "...", "updated": "..."}],
  "article_categories": [{"sys_id": "<32 hex>", "label": "VPN", "knowledge_base": "<sys_id>", "active": true, "created": "...", "updated": "..."}],
  "articles": [{"sys_id": "<32 hex>", "short_description": "Reconnect the VPN", "text": "<p>...</p>", "knowledge_base": "<sys_id>", "category": "<sys_id>", "article_type": "html", "workflow_state": "published", "author": "<user>", "views": 12, "created": "...", "updated": "..."}],
  "catalog_categories": [],
  "catalog_items": []
}
```

Times are UTC. The list of resolution codes and of categories is the case's, since each company has its own.

## Quirks kept, because the real connector has them

- No tool shows an incident's caller, group, impact, urgency, comments or resolution. A verifier sees them in the final state.
- `get_article` always gives an empty `workflow_state`, `list_categories` always says `active: false`, and `list_knowledge_bases` never names managers: it misreads ServiceNow's answer.
- `list_articles` and `list_categories` give some values as `{display_value, value}`.
- In `create_article` the title replaces the short description; in `update_article` the short description replaces the title.

## Not documented: our choices

| Point | Choice |
|---|---|
| A priority that impact and urgency do not give | refused, naming the pairs that give it (the real one may answer success and recalculate) |
| Impact and urgency not given | 3 - Low both |
| Order of a list | the data's, new ones last |
| Case and accents in a search | ignored; an article's `&amp;` is found as `&` |
| `^` in a filter | refused: it would add conditions of its own |
| A person or group in a field | a sys_id, or the exact user name or group name |
| Unknown category, state, code, person | refused, listing what there is (the real one may store them or find nothing) |
| An empty text in an update | refused: the connector drops it and answers success |
| Changing a published article | in place, as the connector asks; ServiceNow's form makes a new version instead [KNOW-V] |
| A new category on an incident | drops a subcategory it does not have |
| Failure texts | ours, saying what to do; the connector gives only an HTTP status |

## Sources (read 25 December 2026; D/ is `https://www.servicenow.com/docs/`, C/ `https://www.servicenow.com/community/`)

- [MCP] D/r/intelligent-experiences/configure-client-connect-server.html
- [PRIO] D/r/yokohama/it-service-management/incident-management/def-prio-lookup-rules.html
- [STATE] D/r/yokohama/it-service-management/incident-management/c_IncidentManagementStateModel.html
- [TABLE] D/bundle/yokohama-api-reference/page/integrate/inbound-rest/concept/c_TableAPI.html
- [OPS] D/bundle/yokohama-platform-user-interface/page/use/common-ui-elements/reference/r_OpAvailableFiltersQueries.html
- [KNOW] D/bundle/yokohama-servicenow-platform/page/product/knowledge-management/reference/r_KnowledgeWorkflows.html
- [KNOW-V] D/bundle/yokohama-servicenow-platform/page/product/knowledge-management/concept/article-versioning.html
- Community posts, seen as search extracts only, since the site refuses fetching: [C-CLOSE] C/developer-forum/how-to-make-quot-resolution-code-quot-and-quot-resolution-notes/td-p/1416230 · [C-ASSIGN] C/developer-forum/incident-state-to-in-progress-when-assigned-to/m-p/1367187 · [C-ACL] C/incident-management-forum/all-the-fields-get-read-only-when-incident-closed/m-p/2838909 · [C-OR] C/developer-forum/encoded-query-add-or-condition-query/m-p/2098144
