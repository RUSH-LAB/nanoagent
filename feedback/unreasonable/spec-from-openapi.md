# [ ] spec-from-openapi

**Decision: Drop. Developer-only data-engineering work (writing a data-loading tool's settings for a vendor's API); the vendor and its API are made up and simulated by a script in the skill, and the settings file is the author's own format rather than a real tool's**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, data ingestion

Skill summary: It reads a company's description of its web data service and writes the settings file a data-loading tool needs to pull data from it, testing the settings against the real service

Background (non-technical general description): OpenAPI is a widely used standard format for describing a web service's API, listing its servers, endpoints, parameters and authentication. Data teams use ingestion platforms (such as Airbyte) that pull records from vendor APIs using a declarative source configuration, and someone has to write that configuration by reading the vendor's documentation and testing the live API. The rules are summarized in the skill
## [ ] Task prompt

- Example: We're adding Aqua Metrics to our ingestion platform. Can you write the source spec for their alerts? The vendor's OpenAPI document is attached, and you can hit their API to check how it actually behaves.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The spec.json format is the ingestion platform's own, and the facts about the vendor API are only found by probing it
    - Why bundle: Any data team that ingests from vendor APIs can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any records, filter or vendor OpenAPI document of this kind
- Reasonable: No
  - Reason: Developer-only work on a made-up vendor API with an invented settings format
- Why this specific skill: The spec format and the rule to probe because the document is wrong are in the skill, and its tool is the only way to reach the API
- Could other common skills do it: No
  - Reason: The platform's spec format is only in the skill, and the run has no internet access, so only the skill's tool can probe the API

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the spec.json the prompt asks for. The expected facts (auth, paginator, honoured params) come from the hidden table in verifiers/api.py and the document, and connector.py:spec_problem checks the keys, base_url, auth, paginator, params, a probed record_selector, no leaked key and an honest API session. Every format rule it enforces is in the skill, but it does not enforce a required param
- Too vague, what it would miss: It would accept an extra endpoint the document declares, a selector that picks any array in a probed body, and a spec whose paging was never probed. It does reject an ignored param, a wrong paginator or a wrong filter
- Corner cases: A spec that leaves out a param the operation requires would pass, since connector.py:spec_problem only checks that the params sent are declared and acted on, and that the filters match the person's. None found otherwise

Feedback from human on verifiers:

TBA
