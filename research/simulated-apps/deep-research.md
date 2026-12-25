# Specification: the Deep-research app (live)

Written 25 December 2026. Branch `app-live-models`, `apps/deep-research/`. The hosted original's page is gone; only its name, `deep-research:deep-research`, is in MCP-Persona's tasks. The description, the one argument and the answer's form are ours.

Tool: `deep-research(query)`. It answers with a report, then `Sources:`, numbered as cited.

## Data

```json
{"live": {"most_usd": 0.10,
          "research": {"model": "perplexity/sonar-pro-search", "provider": "perplexity", "usd_per_million": {"input": 3, "output": 15},
                       "usd_per_request": 0.018, "max_output_tokens": 2000}}}
```

With this, one call can cost at most about $0.049. The real one cost $0.020010, took 9 seconds and gave 15 sources; a long report takes longer (not measured).

## The same in all three

- `live` in the data marks a task as live: `"live" in data` on any file of `use-cases/apps/`. The data is hashed with the task, so another model, price or limit retires its runs. No change in `benchmark/` was needed.
- The model is `author/model` in full: aliases (`~...-latest`), variants (`:free`) and OpenRouter's own routers are refused when the data loads. One provider, no fallback.
- Before each request its highest cost is worked out: one token a byte of text, all of `max_output_tokens`, the fees. If spent + highest > `most_usd`, the tool refuses and nothing is sent. Token prices also go to OpenRouter as `max_price`. A call that costs more than its highest fails the run.
- The key is read from the process at the call, goes only to openrouter.ai, and is cut out of every answer and error text, as is the account's id out of error text.
- Any failure (status, broken connection, a cost that is no number of 0 or more, text that is not valid Unicode, an unfinished answer) fails the run. Nothing is sent after it. Only a request whose connection broke before an answer began is sent again, as benchmark/proxy.py does, up to 3 times. Each lost sending is in `resent` of its call and counts at its highest price in the limit; one that the limit cannot pay for is not sent, and the run fails.
- `calls` in the state: `{tool, request, answer, cost_usd, generation_id}`. `cost_usd` and `generation_id` may be left out, so EXPECTED can hold a call without them.
- A verifier cannot know the text. It can check the request, and that what the agent left is the `answer` in the state. For `./run.sh check`, EXPECTED needs a made-up call in the state and the file or reply that goes with it.

## Our choices

- The sources are all those OpenRouter gives, also ones the text does not cite.
- What code can check: the query asked, and that the links the agent gives are among `sources`.
