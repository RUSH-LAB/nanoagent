"""Use case 007 of llm-trace-auditor: trace-03-tool-agent, tool-calling mode: the model asks for similar examples, then answers."""

from runs import answer, check_answer

# Per model, the dollars per million input and output tokens the message states.
PRICES = {'Qwen/Qwen2.5-Coder-1.5B-Instruct': (0.5, 1.5)}
EXPECTED = answer("007", PRICES)


def check(run):
    return check_answer(run, "007", PRICES)
