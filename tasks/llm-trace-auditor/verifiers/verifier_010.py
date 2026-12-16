"""Use case 010 of llm-trace-auditor: a hand-made trace: an explanation by the 1.5B coder model, then a gpt-4o-mini grader whose score parser fails."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5), 'gpt-4o-mini': (0.15, 0.6)}
EXPECTED = answer("010", PRICES)


def check(run):
    return check_answer(run, "010", PRICES)
