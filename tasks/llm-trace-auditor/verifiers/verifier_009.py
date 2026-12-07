"""Use case 009 of llm-trace-auditor: a hand-made trace: an answer served from the semantic cache while the LSH retriever fails, with no LLM call."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("009", PRICES)


def check(run):
    return check_answer(run, "009", PRICES)
