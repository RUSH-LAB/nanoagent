"""Use case 008 of llm-trace-auditor: trace-08-tie, two branches and two LLM calls end at the same millisecond (tie rules)."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("008", PRICES)


def check(run):
    return check_answer(run, "008", PRICES)
