# Verifier development and testing prompts

I used these prompts to develop and test the five Python verifiers with Claude Code. The index links to 22 distinct development messages. Each H number identifies a message in the original conversation. Select a task to read its record or a message number to jump to that prompt.

| Task | Selected topics | Development messages |
|---|---|---|
| [SQL Query Repair](sql-query-repair.md) | Equivalent SQL queries and date boundaries | [H460](sql-query-repair.md#h460), [H567](sql-query-repair.md#h567), [H819](sql-query-repair.md#h819), [H1008](sql-query-repair.md#h1008), [H1091](sql-query-repair.md#h1091) |
| [Invoice Reconciliation](invoice-reconciliation.md) | Overlapping exports and corrected payments | [H1596](invoice-reconciliation.md#h1596), [H1705](invoice-reconciliation.md#h1705), [H1732](invoice-reconciliation.md#h1732), [H2740](invoice-reconciliation.md#h2740) |
| [JSON Schema Migration](json-schema-migration.md) | Duplicate keys, field types and migration rules | [H2128](json-schema-migration.md#h2128), [H2275](json-schema-migration.md#h2275), [H2302](json-schema-migration.md#h2302), [H2570](json-schema-migration.md#h2570) |
| [Dependency Ordering](dependency-ordering.md) | Valid job orders, reusable workflows and patches | [H2570](json-schema-migration.md#h2570), [H2875](dependency-ordering.md#h2875), [H2917](dependency-ordering.md#h2917), [H3798](dependency-ordering.md#h3798), [H3933](dependency-ordering.md#h3933), [H4279](dependency-ordering.md#h4279) |
| [Log Failure Detection](log-failure-detection.md) | Timestamp ties, quoted events and scheduled jobs | [H4534](log-failure-detection.md#h4534), [H4801](log-failure-detection.md#h4801), [H5033](log-failure-detection.md#h5033), [H5218](log-failure-detection.md#h5218) |

## How the verifiers work

![Claude Code helped with development and testing. Python checks the submission against the original files and task rules without calling an LLM.](../figures/verifier-workflow.png)

## Scope of the record

Each block preserves the saved wording, including line breaks, earlier plans and provisional figures. The headings and source paths are editorial. Paths refer to `COMP580-Section2-Final-Evidence.zip`. The handwritten requests used as benchmark inputs appear here only when I included them in a development message.

- [H2570](json-schema-migration.md#h2570) covers two tasks. I stored it once and linked it from both.
- [H3798](dependency-ordering.md#h3798) preserves only the part of a longer message about Dependency Ordering. An editorial note marks where 20 lines are missing inside that part.
- I shortened the prompts for JSON cases 006–010 to remove instructions already in the skill. I found no record of a separate request to Claude Code for this edit. For Log Failure Detection, [H5033](log-failure-detection.md#h5033) contains the approval and the five case prompts. I found no separate implementation request.

I later replaced the duplicate-detection idea in the early messages with the workspace briefing experiment. A request to run a check does not establish that the check passed. In particular, the separate review count mentioned in H2570 has no surviving raw test output. Section 2 describes the tests supported by the saved results.

## Supporting records

The following three items are separate from the 22 development messages.

- [H2452](json-schema-migration.md#h2452) records a punctuation decision for JSON 009.
- [H2836](dependency-ordering.md#h2836) records the command that started the Dependency Ordering task.
- [H3981](dependency-ordering.md#h3981) records menu choices for Dependency Ordering 008 and 006.
