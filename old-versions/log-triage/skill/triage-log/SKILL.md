---
name: triage-log
description: Determines the root cause fault in a system log and cites the exact causal line. Use when given a chronological log and asked to pick from six fault types and provide the evidence line.
---

# Triage log

## Goal

You are given a log of system events, one per line, in the order they were written. Your job is to identify the single underlying fault that explains the whole sequence, and to quote the exact line that is the cause.

## The Log

- Every line is true. Take each statement as accurate, however it may be a consequence of something earlier, not a cause itself.
- The entries are presented in chronological order, but the loudest or most alarming line is often not the first one and not necessarily the cause.
- Most lines are symptoms: a full disk makes writes slow and sockets time out, a killed process stops answering health checks, a failed configuration load leads to refused connections, and so on.

## Choosing the Fault

- Pick one fault from the six options given to you in the prompt: `disk-full`, `auth-rejected`, `timeout`, `bad-config`, `rate-limited`, `out-of-memory`.
- Your choice must be the actual underlying problem, not a symptom.
- To find it, ask: “If which single line had not happened, would the other lines be unexplained?” That line is the cause; the rest follow from it.
- The cause line is the one that, once removed, makes the sequence fall apart — the others become coincidences. That is what you are diagnosing.

## Citing the Evidence

- After you have identified the fault, you must quote the exact line from the log that is the cause.
- Copy it verbatim, including its timestamp, level (e.g. `INFO`, `WARN`, `ERROR`), and all its text. Do not paraphrase, shorten, or reformat it.
- Do not compose a new line or combine parts of lines. It must be a line that actually appears in the log.

## Judgement

- The fault and the cited line are judged separately. Naming the fault correctly is the diagnosis; quoting the correct line is the working.
- A line that is not in the log at all is worse than a wrong line that does appear. So always choose an existing line if you can.
- Use the log as given; there is no missing information and no need to invent causes.

## Working Through It

- Read the entire log in order.
- Identify the chain: which line is the earliest independent root cause?
- Check that each later line is a plausible consequence of that cause.
- If two lines seem equally plausible, choose the one whose removal would leave the rest truly random — the one that everything else depends on.
- Then select the matching fault type from the six options.

Remember: you are not being asked to fix the problem, only to diagnose it and point to the line that started it all.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": "<one of night-batch, api-gateway, report-worker, edge-proxy>",
  "fault": "<one of disk-full, auth-rejected, timeout, bad-config, rate-limited, out-of-memory>",
  "evidence": "<string>"
}
```

Its fields:

- `case` (one of `night-batch`, `api-gateway`, `report-worker`, `edge-proxy`)
- `fault` (one of `disk-full`, `auth-rejected`, `timeout`, `bad-config`, `rate-limited`, `out-of-memory`): What actually went wrong
- `evidence` (text): The cause line, copied exactly as it appears in the log
