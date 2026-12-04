"""Use case 001 of gapmap-concept-normalize: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/gapmap-concept-normalize/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'dataset': 'edge-cases',
 'strip_plurals': True,
 'papers': [{'paper_id': 'E1', 'concepts': ['large language model']},
            {'paper_id': 'E10',
             'concepts': ['graphs neural network',
                          'question answering',
                          'word embedding',
                          'word embeddings']},
            {'paper_id': 'E2', 'concepts': []},
            {'paper_id': 'E3', 'concepts': []},
            {'paper_id': 'E4', 'concepts': ['decoder only model', 'machine translation']},
            {'paper_id': 'E5', 'concepts': ['bias', 'gender bia', 'news']},
            {'paper_id': 'E6',
             'concepts': ['case study', 'parallel corpus', 'sentiment analysis', 'ties', 'word class']},
            {'paper_id': 'E9', 'concepts': ['gas', 'generative adversarial network', 'net']}]}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {"refused"} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {"refused": "<why>"}'}
    pending = [("answer.json", answer, EXPECTED)]
    while pending:
        where, got, want = pending.pop()
        if isinstance(want, dict) and isinstance(got, dict):
            if set(got) != set(want):
                return {"correct": False, "reason": f"{where} has the fields {sorted(got)}, not {sorted(want)}"}
            pending += [(f"{where}.{key}", got[key], want[key]) for key in reversed(list(want))]
        elif isinstance(want, list) and isinstance(got, list):
            if len(got) != len(want):
                return {"correct": False, "reason": f"{where} has {len(got)} entries, not {len(want)}"}
            pending += [(f"{where}[{index}]", got[index], want[index]) for index in reversed(range(len(want)))]
        elif isinstance(got, bool) != isinstance(want, bool) or isinstance(got, (dict, list)) or got != want:
            return {"correct": False, "reason": f"{where} is {json.dumps(got)}, not {json.dumps(want)}"}
    return {"correct": True, "reason": "answer.json equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
