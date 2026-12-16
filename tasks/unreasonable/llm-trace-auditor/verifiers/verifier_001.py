"""Use case 001 of llm-trace-auditor: the student's trace-02-retry, The first LLM call times out and is retried after a back-off."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("001", PRICES)


def check(run):
    return check_answer(run, "001", PRICES)
