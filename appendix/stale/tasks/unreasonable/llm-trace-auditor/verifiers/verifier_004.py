"""Use case 004 of llm-trace-auditor: the student's trace-06-failed, Every LLM call fails; the trace itself ends in error."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("004", PRICES)


def check(run):
    return check_answer(run, "004", PRICES)
