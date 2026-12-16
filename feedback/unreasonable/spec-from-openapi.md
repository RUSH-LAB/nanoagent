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

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: verifiers/api.py, contract.py, engine.py and fixtures/records.json removed; a generic API simulator in the skill's tools/api.py (102 lines changed) and per-vendor fixtures (aqua-metrics, brightdesk, ledgerline, mintleaf, orbitcast, tidewater-freight .json, sealed by fixtures/seal.py) replace them; connector.py rewritten to check each endpoint's pagination and auth against the simulated API; cases 001-005's .api/session.bin rebuilt; use-cases/006-010.json added, each with a vendor OpenAPI document and .api/session.bin, and verifier_006-010.py. SKILL.md: the API may also require a param it calls optional, put records elsewhere or match another form of a value; the API wins over the document; never use a deprecated operation; a filter value is the one the API matches on, looking up an id through the API when the person names something filtered by id
- Review points it touches: Decision (Drop: developer-only data engineering on a made-up vendor API, an invented settings format): not addressed; vendors are still made up and simulated by the skill's script. Verifier, Too vague / Corner cases: the review says a spec leaving out a required param would pass; the skill now says to send a param the API requires, and connector.py is rewritten (whether it now rejects that was not checked). Skills: the SKILL.md probing and params rules are expanded
- Your update:

### PR #97 (Federico-Shih, fs72): fs72: task fixes, two new tasks, and claude-onepass's comparison on them
- Merged: yes, through PR #83: every commit of #97 is in #83, so after #83's merge nothing of #97 was left to merge
- What changed: same task changes as PR #83: verifiers/api.py, contract.py, engine.py and fixtures/records.json removed; a generic API simulator in the skill's tools/api.py (102 lines changed) and per-vendor fixtures (aqua-metrics, brightdesk, ledgerline, mintleaf, orbitcast, tidewater-freight .json, sealed by fixtures/seal.py) replace them; connector.py rewritten to check each endpoint's pagination and auth against the simulated API; cases 001-005's .api/session.bin rebuilt; use-cases/006-010.json added, each with a vendor OpenAPI document and .api/session.bin, and verifier_006-010.py. SKILL.md: the API may also require a param it calls optional, put records elsewhere or match another form of a value; the API wins over the document; never use a deprecated operation; a filter value is the one the API matches on, looking up an id through the API when the person names something filtered by id
- Review points it touches: Decision (Drop: developer-only data engineering on a made-up vendor API, an invented settings format): not addressed; vendors are still made up and simulated by the skill's script. Verifier, Too vague / Corner cases: the review says a spec leaving out a required param would pass; the skill now says to send a param the API requires, and connector.py is rewritten (whether it now rejects that was not checked). Skills: the SKILL.md probing and params rules are expanded
- Your update:
