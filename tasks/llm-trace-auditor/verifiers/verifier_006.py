"""Use case 006 of llm-trace-auditor: trace-01-simple, one retrieval-augmented explanation: retrieve, prompt, LLM, parse."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("006", PRICES)


def check(run):
    return check_answer(run, "006", PRICES)
