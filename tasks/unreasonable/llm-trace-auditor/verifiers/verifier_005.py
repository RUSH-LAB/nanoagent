"""Use case 005 of llm-trace-auditor: the student's trace-07-nested, A batch of two explanations nested two chains deep, then a report."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("005", PRICES)


def check(run):
    return check_answer(run, "005", PRICES)
