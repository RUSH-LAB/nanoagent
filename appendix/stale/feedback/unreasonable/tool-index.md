# [ ] tool-index

**Decision: Drop. Developer-only work on AI agents (like prompt-context-packer and schema-call-check), and it is text formatting under the author's own rules (first sentence, cut at 99 characters, sort, flag repeated names) that a few lines of code do**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, tool catalogs

Skill summary: It turns a list of tools and their descriptions into a compact one-line-per-tool index, or reports the tool names that appear more than once instead

Background (non-technical general description): AI assistants can call external tools, each described by a name and a short description, and a long tool list takes up space in the assistant's context. Developers therefore build compact indexes that list each tool in one short line. This task works from such a tool list in the style of the Model Context Protocol, a common standard for connecting tools to AI assistants

## [ ] Task prompt

- Example: I want to drop a compact tool index into our agent's system prompt instead of the full schemas. Attached is the tool list our server exports. Can you build the index, one line per tool?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The index format is this team's own: how a summary is cut, truncated and sorted, and what happens with repeated names
    - Why bundle: Anyone with an agent's tool list can use it, and it can work together with other skills for agent setup
- Unique and specific to the task prompt: No
  - Reason: It works for any tool list export, not just these prompts
- Reasonable: No
  - Reason: Developer-only formatting under the author's own rules
- Why this specific skill: The summary, truncation and sort rules are exact and only exist in the skill
- Could other common skills do it: No
  - Reason: The sentence rule, the 100 and 99 character cuts and the sort order are only in the skill, so no common skill could give the same lines

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the index the prompt asks for. The expected lines are computed from the case's tools.json by a solver in verifiers/index.py, and every rule it applies (collapse, first sentence, cut at 99 plus the ellipsis, sort, Duplicate lines) is in the skill
- Too vague, what it would miss: Not too vague; it compares every line exactly and the line count (index.py:76-86)
- Corner cases: None found in the rules. It is strict on layout, so a line with leading spaces inside the answer block is rejected (only trailing spaces are removed, index.py:73)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #56 (23saraw, NetID not given in the PR; Sara Wan): Add use cases 006-010 to bill-split, meal-plan-grocery, schema-call-check, tool-index and word-guess
- Merged: yes
- What changed: added use cases 006-010 (18-25-tool exports; two cases merge three server exports; one has "U.S." ending a sentence). verifiers/index.py: expected() takes the tool lists to read (default tools.json); cases 001-005 and their expected answers unchanged. Skill unchanged.
- Review points it touches:
  - Decision (drop: developer-only text formatting under the author's own rules): not addressed.
  - Difficulty: PR's Codex pilot 10/10 right, 5.3 mean tool calls.
- Your update:
