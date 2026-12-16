"""Use case 003 of llm-trace-auditor: the student's trace-05-judge, An explanation, then a second model grades it (two models, two prices)."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5), 'Qwen/Qwen2.5-Coder-7B-Instruct': (3.0, 15.0)}
EXPECTED = answer("003", PRICES)


def check(run):
    return check_answer(run, "003", PRICES)
