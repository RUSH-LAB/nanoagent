# Specification: the DeepSeek app (live)

Written 25 December 2026. Branch `app-live-models`, `apps/deepseek/`. Connector: DMontgomery40/deepseek-mcp-server at `7a08656b` (MIT, LICENSE kept).

Tools, 4 of 11: `chat_completion, list_models, reset_conversation, list_conversations`. Left out: files, images, function tools, streaming, FIM completion, create_response, balance.

## Data

```json
{"live": {"most_usd": 0.02,
          "chat": {"model": "deepseek/deepseek-v4.1-flash-1017", "provider": "together/us",
                   "usd_per_million": {"input": 0.375, "output": 1.5}, "max_output_tokens": 4000}},
 "conversations": {"picnic": [{"role": "user", "content": "Write an invitation to our picnic."}, {"role": "assistant", "content": "Join us on Saturday!"}]}}
```

With this, one answer can cost at most about $0.006; the real one cost $0.000156 and took 1 second.

## The same in all three

- `live` in the data marks a task as live: `"live" in data` on any file of `use-cases/apps/`. The data is hashed with the task, so another model, price or limit retires its runs. No change in `benchmark/` was needed.
- The model is `author/model` in full: aliases (`~...-latest`), variants (`:free`) and OpenRouter's own routers are refused when the data loads. One provider, no fallback.
- Before each request its highest cost is worked out: one token a byte of text, all of `max_output_tokens`, the fees. If spent + highest > `most_usd`, the tool refuses and nothing is sent. Token prices also go to OpenRouter as `max_price`. A call that costs more than its highest fails the run.
- The key is read from the process at the call, goes only to openrouter.ai, and is cut out of every answer and error text, as is the account's id out of error text.
- Any failure (status, broken connection, a cost that is no number of 0 or more, text that is not valid Unicode, an unfinished answer) fails the run. Nothing is sent after it. Only a request whose connection broke before an answer began is sent again, as benchmark/proxy.py does, up to 3 times. Each lost sending is in `resent` of its call and counts at its highest price in the limit; one that the limit cannot pay for is not sent, and the run fails.
- `calls` in the state: `{tool, request, answer, cost_usd, generation_id}`. `cost_usd` and `generation_id` may be left out, so EXPECTED can hold a call without them.
- A verifier cannot know the text. It can check the request, and that what the agent left is the `answer` in the state. For `./run.sh check`, EXPECTED needs a made-up call in the state and the file or reply that goes with it.

## Our choices

- `reasoning_effort` takes none, low, high, max: what OpenRouter lists for this model. Thinking counts in `max_output_tokens`.
- The answer has the connector's form: the text, then `Reasoning:` and the thinking. An agent that passes it on must leave that out; the state holds the two apart (`text`, `reasoning`).
- A cut-off text says so. A conversation is never shortened.
