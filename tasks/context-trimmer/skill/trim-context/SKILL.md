---
name: trim-context
description: Apply our support bot's context-trimming policy to its session logs under a token budget, and report what each session keeps and evicts.
---

# Trim a session's context

Our support bot logs each session as a JSON Lines file (`session-<n>.jsonl`), one message a line, oldest first. Every line has an `id`, a `role` (`system`, `user`, `assistant`, `tool_call` or `tool_result`) and `tokens`, the message's token count as the bot measured it, plus its content. A `tool_result` line has `answers`, the id of the `tool_call` it answers. Use the `tokens` field exactly as written: never count tokens yourself.

Before each model call the bot trims the session's history to the token budget the person gives you. A session's total is its messages' `tokens` added up.

## The policy

**Protected.** Two kinds of message are never evicted: every `system` message, wherever it stands in the session, and the last `user` message. An earlier user message is not protected. Everything else can go.

**Nothing to do.** If the total is already at most the budget (exactly at the budget included), evict nothing: the status is `unchanged`.

**Evicting.** Otherwise evict one item at a time and check the total after each one. Stop the moment the total is at most the budget, and never evict more than that needs.

1. First pass: the `tool_result` messages, oldest first. The `tool_call` each one answers stays where it is.
2. Second pass, only if it is still over: whatever unprotected messages are left, oldest first. Evicting a `tool_call` takes its `tool_result` with it as one step, if that result is still there.

**Status.** If everything unprotected has gone and the total is still over the budget, only the protected messages are left and the status is `overflow`. Otherwise, if anything was evicted, the status is `trimmed`.

## Output format

End your reply with `<answer>`, then three lines per session, then `</answer>`, each on a line of its own. With several sessions, take them in order of file name. A session's lines are:

- `Session <file name without .jsonl>: <status>, <total> tokens`, the total being what the kept messages add up to;
- `Kept: <ids>`, the ids still in the context, in the session's own order, separated by single spaces;
- `Evicted: <ids>`, the ids evicted, in the order they were evicted (which is not the session's order once both passes run), separated by single spaces, or `Evicted: none`.

For example:

```
<answer>
Session session-0101: trimmed, 812 tokens
Kept: m01 m02 m03 m05 m06
Evicted: m04
</answer>
```
