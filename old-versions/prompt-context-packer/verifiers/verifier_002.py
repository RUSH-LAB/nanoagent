"""Use case 002 of prompt-context-packer: did the agent write the packed prompt with the right examples?

The prompt file must exist; its "### Example <n>: <id> (similarity ...)" headings must name EXPECTED's examples
in order, numbered from 1, and its token count (regex \\w+|[^\\w\\s]) must equal EXPECTED's.
"""

import re
from pathlib import Path

EXPECTED = {
    "path": "prompts/q05-advanced.md",
    "example_ids": [
        "mbpp-912",
        "mbpp-608",
        "mbpp-918"
    ],
    "total_tokens": 772
}


def check(run):
    path = Path(run) / "workspace" / EXPECTED["path"]
    if not path.is_file():
        return {"correct": False, "reason": f"no prompt file {EXPECTED['path']}"}
    text = path.read_text(encoding="utf-8")
    headings = re.findall(r"^### Example (\d+): (\S+) \(similarity \d\.\d{3}\)\s*$", text, re.MULTILINE)
    numbers = [int(number) for number, _ in headings]
    ids = [example for _, example in headings]
    if numbers != list(range(1, len(ids) + 1)):
        return {"correct": False, "reason": f"the examples are numbered {numbers}"}
    if ids != EXPECTED["example_ids"]:
        return {"correct": False, "reason": f"the prompt holds {ids}, not {EXPECTED['example_ids']}"}
    tokens = len(re.findall(r"\w+|[^\w\s]", text))
    if tokens != EXPECTED["total_tokens"]:
        return {"correct": False, "reason": f"the prompt has {tokens} tokens, not {EXPECTED['total_tokens']}"}
    return {"correct": True, "reason": "the prompt holds the right examples in order with the right token count"}
