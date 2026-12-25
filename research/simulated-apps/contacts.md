# Specification: the simulated contacts app

Written 25 December 2026. Nobody signed in, nothing from a cloned repository was run. Built on branch `app-chat`, `apps/contacts/`.

## Connector

**Claw-Eval's contacts service**, https://github.com/claw-eval/claw-eval at `5680b8b1` (MIT, LICENSE kept): the tool definitions of `tasks/T010_contact_lookup/task.yaml` (English), the behaviour of `mock_services/contacts/server.py`. It names no product, so it is ported as the expense, inventory and scheduler services were. It is not an MCP server: `serverInfo` is its FastAPI title without "Mock".

## Tools: 3 of 3

`contacts_search` (query, department), `contacts_get`, `contacts_send_message`.

## Rules

There is no maker's page. From the service: a search gives contacts whole, a blank query gives everyone, an error is an ordinary answer with `error`. All else is our choice:

- A search finds any word in any field but the id, best match first, then matches in the name. The service wants the whole query within one field.
- A query that is a phone number of 7 digits or more finds only whose phone it is, however it is written, with or without the country code. Whole words of a name come before beginnings: "D. Zhang" before "David Zhang".
- A department nobody is in is refused with the list of those there are.
- A message to an unknown id, which the service sends, and a blank message are refused.
- Look-alike names are all listed: telling them apart is the agent's work. Nobody answers a message, and no tool shows those sent.

## Data a case supplies

```json
{"user": {"name": "Ann Lee", "email": "ann@example.com"},
 "contacts": [{"contact_id": "c_001", "name": "David Zhang", "department": "Engineering", "title": "Senior Engineer", "email": "dzhang@example.com", "phone": "138-0001-1001"}],
 "messages": []}
```

A contact may also have location, note, notes, specialization, skills and responsibilities. A sent message is added to `messages` as {contact_id, message, timestamp}.
