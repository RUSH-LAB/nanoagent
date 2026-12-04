"""Use case 001 of keyword-rubric: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/keyword-rubric/verifiers/verifier_001.py <run folder>

Many rubrics are right, so check scores the rubric the way the task does: answer.json must hold only
question_id NQ004 and a valid rubric, and the rubric's scores of the five dataset responses must be within a
mean absolute error of 1.0 of the teachers' overall means. EXPECTED is one right answer.
"""

import json
import re
import unicodedata
import sys
from pathlib import Path

EXPECTED = {'question_id': 'NQ004',
 'rubric': [{'alternatives': [{'all_of': ['stack'], 'none_of': []}]},
            {'alternatives': [{'all_of': ['state'], 'none_of': []}]},
            {'alternatives': [{'all_of': ['pushed'], 'none_of': []}]},
            {'alternatives': [{'all_of': ['popped'], 'none_of': []}]}]}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    responses = {'S1': 'In recursive algorithms, a stack stores function call information, preserving the state of '
                       'each call. This allows the program to backtrack and continue from the correct state after '
                       'recursion.',
                 'S2': 'Function Call Management: When a recursive function is called, the current state '
                       '(including local variables, return address, etc.) is pushed onto the stack. This allows '
                       'the function to resume correctly after the recursive call completes1.\n'
                       'Backtracking: Stacks help in backtracking by storing the state of each recursive call. '
                       'When a base condition is met, the function returns, and the stack unwinds, restoring the '
                       'previous state\n'
                       'Memory Management: Each recursive call uses stack space to store its execution context. '
                       'This is managed automatically by the system stack, ensuring that each call has its own '
                       'context.',
                 'S3': 'when the computer calls the recursive function the stack is used to keep in memory the '
                       'track of all function calls and the outcoming result ',
                 'S4': '1-Save State: It stores each function call’s state (variables, return point).\n'
                       '2-Manage Calls: Each new call adds a layer (stack frame) to the stack.\n'
                       '3-Unwind: When a base case is reached, it removes layers one by one, returning results in '
                       'the correct order.\n'
                       '4-Handle Order: Ensures the most recent call finishes before earlier ones resume.\n'
                       '\n'
                       '\n'
                       '\n'
                       '\n'
                       '\n',
                 'S5': 'A stack is a data structure that operates on a Last In, First Out (LIFO) principle, '
                       'meaning that the last element added is the first one removed. The stack manages the '
                       'control of the function call in the recursive algorithm by saving the state of each '
                       'call—involving the local variables and the returning point. Each recursive call adds a new '
                       'frame to the stack, which is popped off when each of the calls are finished and return to '
                       'their caller. Management on the stack guarantees every different call to a function; its '
                       'private context allows recursion to proceed and unwind correctly. However, if it becomes '
                       'too deep, the call may result in a potential stack overflow with excessive recursion.'}
    teacher_means = {'S1': 1.8800000000000001, 'S2': 2.2, 'S3': 1.72, 'S4': 2.24, 'S5': 2.64}
    if not isinstance(answer, dict) or set(answer) != {"question_id", "rubric"}:
        return {"correct": False, "reason": "answer.json must hold exactly question_id and rubric"}
    if answer["question_id"] != EXPECTED["question_id"]:
        return {"correct": False, "reason": f"question_id is {json.dumps(answer['question_id'])}, not {json.dumps(EXPECTED['question_id'])}"}
    rubric = answer["rubric"]
    if not isinstance(rubric, list) or not 1 <= len(rubric) <= 20:
        return {"correct": False, "reason": "the rubric needs 1 to 20 keyword groups"}
    used, groups = set(), []
    for number, group in enumerate(rubric, 1):
        if not isinstance(group, dict) or set(group) != {"alternatives"} or not isinstance(group["alternatives"], list) or not 1 <= len(group["alternatives"]) <= 20:
            return {"correct": False, "reason": f"group {number} needs exactly alternatives, a list of 1 to 20"}
        alternatives = []
        for alternative in group["alternatives"]:
            if not isinstance(alternative, dict) or set(alternative) != {"all_of", "none_of"} or not all(isinstance(alternative[key], list) and all(isinstance(term, str) for term in alternative[key]) for key in ("all_of", "none_of")):
                return {"correct": False, "reason": f"an alternative of group {number} needs exactly all_of and none_of, lists of text"}
            required = [" ".join(unicodedata.normalize("NFKC", term).casefold().split()) for term in alternative["all_of"]]
            excluded = [" ".join(unicodedata.normalize("NFKC", term).casefold().split()) for term in alternative["none_of"]]
            if not 1 <= len(required) <= 8 or len(excluded) > 8 or any(not term or len(term) > 100 for term in required + excluded):
                return {"correct": False, "reason": f"an alternative of group {number} needs 1 to 8 required and 0 to 8 excluded phrases, each 1 to 100 characters"}
            key = (frozenset(required), frozenset(excluded))
            if len(key[0]) != len(required) or len(key[1]) != len(excluded) or key in used:
                return {"correct": False, "reason": f"group {number} repeats a phrase within an alternative, or repeats an alternative"}
            if key[0] & key[1]:
                return {"correct": False, "reason": f"an alternative of group {number} both requires and excludes a phrase"}
            used.add(key)
            alternatives.append(tuple([re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)") for term in terms] for terms in (required, excluded)))
        groups.append(alternatives)
    errors = []
    for student, text in responses.items():
        text = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
        matched = sum(any(all(p.search(text) for p in required) and not any(p.search(text) for p in excluded) for required, excluded in group) for group in groups)
        errors.append(abs(1 + 3 * matched / len(groups) - teacher_means[student]))
    error = sum(errors) / len(errors)
    if error > 1.0:
        return {"correct": False, "reason": f"the rubric's mean absolute error is {error:.3f}, over the limit of 1.0"}
    return {"correct": True, "reason": f"a valid rubric, with mean absolute error {error:.3f}, within 1.0"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
