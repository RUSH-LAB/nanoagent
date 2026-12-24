---
name: audit-calls
description: Audit an LLM API call log for model swaps by matching each call's output exactly against known models' temperature-0 reference outputs, and save the verdicts as audit.csv.
---

# Audit an API log for model swaps

You get the known models with each one's exact output for every probe prompt at temperature 0 (the references), and a log of API calls, each with its id, the model the API claimed, the prompt id, the temperature and the output.

## Each call, in the log's order

1. **Unverifiable**: the temperature is not 0, or the prompt id is not one of the probes. A reference only holds at temperature 0 on a probe, so do not compare such a call at all, even when its output looks exactly like a reference. It matches no model.
2. Otherwise compare the output with every known model's reference for that probe. A model matches only when the two are **equal character for character**: one changed word, a missing or extra punctuation mark, or a trailing space means no match. Several models can match when they share the same reference.
3. The verdict:
   - **genuine**: the claimed model is among the matching models;
   - **swapped**: some model matches but not the claimed one, including when the claimed model is not a known model at all;
   - **unknown**: no model matches. Never name the "closest" model for such a call.

Read outputs exactly as stored (from the file with code, not by eye), so trailing spaces and punctuation are not lost.

## Output format

Save `audit.csv` in the working folder with the header

```
call_id,verdict,matched_models
```

and one row per call in the log's order: the call id as given, the verdict in lower case (`genuine`, `swapped`, `unknown` or `unverifiable`), and the matching models sorted by name and joined with `;` (empty when none).
