"""Use case 001 of prompt-context-packer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/prompt-context-packer/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'query_id': 'q01',
                 'skill_level': 'beginner',
                 'example_ids': ['mbpp-547', 'mbpp-768', 'mbpp-855'],
                 'path': 'prompts/q01-beginner.md',
                 'total_tokens': 401,
                 'similarity_sum': 0.53},
 'prompts/q01-beginner.md': '# System\n'
                            'You are a patient teaching assistant. The student is a beginner: use plain '
                            'words, define every technical term, and walk through one small example input.\n'
                            "Similar examples from the course bank follow the student's code. Use them only "
                            "for patterns and terminology; they are not the student's code.\n"
                            '\n'
                            "# Student's code\n"
                            '```python\n'
                            'def count_unset_bits(n): \n'
                            '    count = 0\n'
                            '    x = 1\n'
                            '    while(x < n + 1): \n'
                            '        if ((x & n) == 0): \n'
                            '            count += 1\n'
                            '        x = x << 1\n'
                            '    return count\n'
                            '```\n'
                            '\n'
                            '# Similar examples (reference only)\n'
                            '\n'
                            '### Example 1: mbpp-547 (similarity 0.182)\n'
                            'Task: Write a python function to find the sum of hamming distances of all '
                            'consecutive numbers from o to n.\n'
                            '```python\n'
                            'def Total_Hamming_Distance(n):   \n'
                            '    i = 1\n'
                            '    sum = 0\n'
                            '    while (n // i > 0):  \n'
                            '        sum = sum + n // i  \n'
                            '        i = i * 2     \n'
                            '    return sum\n'
                            '```\n'
                            '\n'
                            '### Example 2: mbpp-768 (similarity 0.174)\n'
                            'Task: Write a python function to check for odd parity of a given number.\n'
                            '```python\n'
                            'def check_Odd_Parity(x): \n'
                            '    parity = 0\n'
                            '    while (x != 0): \n'
                            '        x = x & (x - 1) \n'
                            '        parity += 1\n'
                            '    if (parity % 2 == 1): \n'
                            '        return True\n'
                            '    else: \n'
                            '        return False\n'
                            '```\n'
                            '\n'
                            '### Example 3: mbpp-855 (similarity 0.174)\n'
                            'Task: Write a python function to check for even parity of a given number.\n'
                            '```python\n'
                            'def check_Even_Parity(x): \n'
                            '    parity = 0\n'
                            '    while (x != 0): \n'
                            '        x = x & (x - 1) \n'
                            '        parity += 1\n'
                            '    if (parity % 2 == 0): \n'
                            '        return True\n'
                            '    else: \n'
                            '        return False\n'
                            '```\n'
                            '\n'
                            '# Request\n'
                            "Explain the student's code with the sections What it does, How it works, Key "
                            'concepts and Watch out for.\n'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    TOKEN_RE = re.compile(r"\w+|[^\w\s]")
    EXAMPLE_RE = re.compile(r"^### Example (\d+): (\S+) \(similarity", re.MULTILINE)

    def count_tokens(text):
        return len(TOKEN_RE.findall(text))

    def milli(similarity):
        return round(similarity * 1000)

    def prompt_examples(text):
        found = EXAMPLE_RE.findall(text)
        if [int(index) for index, _ in found] != list(range(1, len(found) + 1)):
            return None
        return [example_id for _, example_id in found]

    expected_query_id = "q01"
    expected_skill_level = "beginner"
    expected_path = "prompts/q01-beginner.md"
    base_tokens = 152
    budget_tokens = 404
    min_similarity = 0.15
    student_code = (
        "def count_unset_bits(n): \n"
        "    count = 0\n"
        "    x = 1\n"
        "    while(x < n + 1): \n"
        "        if ((x & n) == 0): \n"
        "            count += 1\n"
        "        x = x << 1\n"
        "    return count  "
    )
    candidates = [
        {"example_id": "mbpp-622", "similarity": 0.206, "tokens": 157},
        {"example_id": "mbpp-511", "similarity": 0.188, "tokens": 89},
        {"example_id": "mbpp-547", "similarity": 0.182, "tokens": 81},
        {"example_id": "mbpp-768", "similarity": 0.174, "tokens": 84},
        {"example_id": "mbpp-855", "similarity": 0.174, "tokens": 84},
        {"example_id": "mbpp-868", "similarity": 0.167, "tokens": 89},
        {"example_id": "mbpp-714", "similarity": 0.161, "tokens": 138},
        {"example_id": "mbpp-853", "similarity": 0.149, "tokens": 138},
    ]
    optimum_example_ids = ["mbpp-547", "mbpp-768", "mbpp-855"]
    by_id = {c["example_id"]: c for c in candidates}

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.is_file():
        return {"correct": False, "reason": "answer.json is missing"}
    try:
        answer = json.loads(answer_path.read_text(encoding="utf-8"))
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}
    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "the agent refused the task"}

    required = ["query_id", "skill_level", "example_ids", "path", "total_tokens", "similarity_sum"]
    missing = [field for field in required if field not in answer]
    if missing:
        return {"correct": False, "reason": "answer.json missing fields: " + ", ".join(missing)}

    if answer["query_id"] != expected_query_id:
        return {"correct": False, "reason": f"query_id is {answer['query_id']!r}, expected {expected_query_id!r}"}
    if answer["skill_level"] != expected_skill_level:
        return {"correct": False, "reason": f"skill_level is {answer['skill_level']!r}, expected {expected_skill_level!r}"}

    ids = answer["example_ids"]
    if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
        return {"correct": False, "reason": "example_ids must be a list of strings"}

    problems = []
    if len(set(ids)) != len(ids):
        problems.append("an example is chosen twice")
    unknown = [i for i in ids if i not in by_id]
    if unknown:
        problems.append("not candidates: " + repr(unknown))
    chosen = [by_id[i] for i in ids if i in by_id]
    below = [c["example_id"] for c in chosen if c["similarity"] < min_similarity]
    if below:
        problems.append(f"below the similarity floor {min_similarity}: {below}")
    total = base_tokens + sum(c["tokens"] for c in chosen)
    if total > budget_tokens:
        problems.append(f"{total} tokens is over the budget of {budget_tokens}")
    if ids != [c["example_id"] for c in sorted(chosen, key=lambda c: (-c["similarity"], c["example_id"]))]:
        problems.append("examples are not ordered most similar first (ties by example_id)")

    prompt_file = Path(workspace) / expected_path
    if answer["path"] != expected_path or not prompt_file.is_file():
        problems.append("the prompt was not rendered with render_prompt at its path")
    else:
        try:
            text = prompt_file.read_text(encoding="utf-8")
        except Exception:
            problems.append("the prompt file is not readable")
        else:
            if prompt_examples(text) != ids:
                problems.append("the rendered prompt does not hold exactly the submitted examples, in order")
            if student_code.strip() not in text:
                problems.append("the rendered prompt does not hold the student's code")
            if count_tokens(text) != answer["total_tokens"] or answer["total_tokens"] != total:
                problems.append("total_tokens does not match the rendered prompt")

    try:
        value = sum(milli(c["similarity"]) for c in chosen)
        if milli(answer["similarity_sum"]) != value:
            problems.append("similarity_sum is not the chosen examples' sum")
    except Exception:
        problems.append("similarity_sum is not numeric")

    if problems:
        return {"correct": False, "reason": "; ".join(problems)}

    best = sum(milli(by_id[i]["similarity"]) for i in optimum_example_ids)
    if value < best:
        return {"correct": False, "reason": f"allowed, but the similarity sum {value / 1000:.3f} is below the best {best / 1000:.3f}"}
    return {"correct": True, "reason": f"the best selection: similarity sum {value / 1000:.3f} in {total} tokens"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
