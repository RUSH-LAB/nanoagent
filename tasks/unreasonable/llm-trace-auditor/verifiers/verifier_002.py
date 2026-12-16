"""Use case 002 of llm-trace-auditor: the student's trace-04-parallel, Two retrievers run in parallel before one LLM call."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("002", PRICES)


def check(run):
    return check_answer(run, "002", PRICES)
