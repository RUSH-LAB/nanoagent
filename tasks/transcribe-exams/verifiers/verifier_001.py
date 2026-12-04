"""Use case 001 of transcribe-exams: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/transcribe-exams/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'path': 'transcriptions/questions.json',
                 'transcription': {'start_page': 20,
                                   'end_page': 24,
                                   'questions': {'34': {'prompt': 'The sinusoidal function f is graphed '
                                                                  'below.',
                                                        'subquestions': ['State the period of the function '
                                                                         'f.',
                                                                         'State the amplitude of the '
                                                                         'function f.',
                                                                         'Write the equation in the form '
                                                                         'f(x) = A sin(Bx) + D to represent '
                                                                         'the sinusoidal function.'],
                                                        'pages': [20]},
                                                 '35': {'prompt': 'A principal wonders what percentage of '
                                                                  'parents at her large high school restrict '
                                                                  'their child’s cell phone privileges. The '
                                                                  'school surveys a random sample of 250 '
                                                                  'parents at the school and finds that 65% '
                                                                  'of them restrict their child’s cell phone '
                                                                  'privileges. The school runs a simulation '
                                                                  'with 400 samples of 250 parents, assuming '
                                                                  'that 65% of them restrict cell phone '
                                                                  'privileges. The simulation results are '
                                                                  'shown below.\n'
                                                                  '\n'
                                                                  'Sample Proportions\n'
                                                                  'Frequency\n'
                                                                  '0\n'
                                                                  '70\n'
                                                                  '10\n'
                                                                  '20\n'
                                                                  '30\n'
                                                                  '40\n'
                                                                  '50\n'
                                                                  '60 Mean = 0.652\n'
                                                                  'SD = 0.031\n'
                                                                  '0.560\n'
                                                                  '0.570\n'
                                                                  '0.580\n'
                                                                  '0.590\n'
                                                                  '0.600\n'
                                                                  '0.610\n'
                                                                  '0.620\n'
                                                                  '0.630\n'
                                                                  '0.640\n'
                                                                  '0.650\n'
                                                                  '0.660\n'
                                                                  '0.670\n'
                                                                  '0.680\n'
                                                                  '0.690\n'
                                                                  '0.700\n'
                                                                  '0.710\n'
                                                                  '0.720\n'
                                                                  '0.730\n'
                                                                  '0.740\n'
                                                                  '0.750',
                                                        'subquestions': ['Use the simulation to determine an '
                                                                         'interval containing the middle 95% '
                                                                         'of simulated proportions. Justify '
                                                                         'your answer. Round all values to '
                                                                         'the nearest hundredth.',
                                                                         'The school district’s '
                                                                         'superintendent worries that less '
                                                                         'than half of parents restrict '
                                                                         'their child’s cell phone '
                                                                         'privileges. Do the simulation '
                                                                         'results support the '
                                                                         'superintendent’s concern? '
                                                                         'Explain.'],
                                                        'pages': [21]},
                                                 '36': {'prompt': 'Lubin pours green tea into a cup to cool. '
                                                                  'The function below can be used to model '
                                                                  'the temperature, in degrees Fahrenheit, '
                                                                  'of Lubin’s tea x minutes after he pours '
                                                                  'it into the cup.\n'
                                                                  'T(x) = 110e^{-0.0453x} + 74',
                                                        'subquestions': ['State the temperature of the tea, '
                                                                         'in degrees Fahrenheit, when Lubin '
                                                                         'poured it into the cup.',
                                                                         'To the nearest tenth, use T(x) to '
                                                                         'determine the average rate of '
                                                                         'change in degrees per minute, from '
                                                                         'x = 0 to x = 5.',
                                                                         'Interpret the value of the average '
                                                                         'rate of change within the given '
                                                                         'context.',
                                                                         'To the nearest tenth of a minute, '
                                                                         'determine how long Lubin must wait '
                                                                         'after pouring his tea into the cup '
                                                                         'before the tea’s temperature '
                                                                         'reaches 120° Fahrenheit.'],
                                                        'pages': [22, 23]}}}},
 'transcriptions/questions.json': {'start_page': 20,
                                   'end_page': 24,
                                   'questions': {'34': {'prompt': 'The sinusoidal function f is graphed '
                                                                  'below.',
                                                        'subquestions': ['State the period of the function '
                                                                         'f.',
                                                                         'State the amplitude of the '
                                                                         'function f.',
                                                                         'Write the equation in the form '
                                                                         'f(x) = A sin(Bx) + D to represent '
                                                                         'the sinusoidal function.'],
                                                        'pages': [20]},
                                                 '35': {'prompt': 'A principal wonders what percentage of '
                                                                  'parents at her large high school restrict '
                                                                  'their child’s cell phone privileges. The '
                                                                  'school surveys a random sample of 250 '
                                                                  'parents at the school and finds that 65% '
                                                                  'of them restrict their child’s cell phone '
                                                                  'privileges. The school runs a simulation '
                                                                  'with 400 samples of 250 parents, assuming '
                                                                  'that 65% of them restrict cell phone '
                                                                  'privileges. The simulation results are '
                                                                  'shown below.\n'
                                                                  '\n'
                                                                  'Sample Proportions\n'
                                                                  'Frequency\n'
                                                                  '0\n'
                                                                  '70\n'
                                                                  '10\n'
                                                                  '20\n'
                                                                  '30\n'
                                                                  '40\n'
                                                                  '50\n'
                                                                  '60 Mean = 0.652\n'
                                                                  'SD = 0.031\n'
                                                                  '0.560\n'
                                                                  '0.570\n'
                                                                  '0.580\n'
                                                                  '0.590\n'
                                                                  '0.600\n'
                                                                  '0.610\n'
                                                                  '0.620\n'
                                                                  '0.630\n'
                                                                  '0.640\n'
                                                                  '0.650\n'
                                                                  '0.660\n'
                                                                  '0.670\n'
                                                                  '0.680\n'
                                                                  '0.690\n'
                                                                  '0.700\n'
                                                                  '0.710\n'
                                                                  '0.720\n'
                                                                  '0.730\n'
                                                                  '0.740\n'
                                                                  '0.750',
                                                        'subquestions': ['Use the simulation to determine an '
                                                                         'interval containing the middle 95% '
                                                                         'of simulated proportions. Justify '
                                                                         'your answer. Round all values to '
                                                                         'the nearest hundredth.',
                                                                         'The school district’s '
                                                                         'superintendent worries that less '
                                                                         'than half of parents restrict '
                                                                         'their child’s cell phone '
                                                                         'privileges. Do the simulation '
                                                                         'results support the '
                                                                         'superintendent’s concern? '
                                                                         'Explain.'],
                                                        'pages': [21]},
                                                 '36': {'prompt': 'Lubin pours green tea into a cup to cool. '
                                                                  'The function below can be used to model '
                                                                  'the temperature, in degrees Fahrenheit, '
                                                                  'of Lubin’s tea x minutes after he pours '
                                                                  'it into the cup.\n'
                                                                  'T(x) = 110e^{-0.0453x} + 74',
                                                        'subquestions': ['State the temperature of the tea, '
                                                                         'in degrees Fahrenheit, when Lubin '
                                                                         'poured it into the cup.',
                                                                         'To the nearest tenth, use T(x) to '
                                                                         'determine the average rate of '
                                                                         'change in degrees per minute, from '
                                                                         'x = 0 to x = 5.',
                                                                         'Interpret the value of the average '
                                                                         'rate of change within the given '
                                                                         'context.',
                                                                         'To the nearest tenth of a minute, '
                                                                         'determine how long Lubin must wait '
                                                                         'after pouring his tea into the cup '
                                                                         'before the tea’s temperature '
                                                                         'reaches 120° Fahrenheit.'],
                                                        'pages': [22, 23]}}}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    start_page = 20
    end_page = 24
    output_path = "transcriptions/questions.json"

    expected_pages = {
        "34": [20],
        "35": [21],
        "36": [22, 23],
    }
    expected_sub_counts = {
        "34": 3,
        "35": 2,
        "36": 4,
    }
    prompt_anchors = {
        "34": "The sinusoidal function",
        "35": "A principal wonders",
        "36": "Lubin pours green tea",
    }
    sub_anchors = {
        "34": (
            "State the period",
            "State the amplitude",
            "represent the sinusoidal function",
        ),
        "35": (
            "middle 95% of simulated proportions",
            "support the superintendent's concern",
        ),
        "36": (
            "when Lubin poured it into the cup",
            "average rate of change in degrees per minute",
            "Interpret the value of the average rate of change",
            "reaches 120",
        ),
    }

    def words(value):
        return " " + " ".join(re.findall(r"\w+", value.casefold())) + " "

    def load_json(path):
        def unique_object(pairs):
            obj = {}
            for key, value in pairs:
                if key in obj:
                    raise ValueError(f"Duplicate JSON key {key!r}")
                obj[key] = value
            return obj

        text = path.read_text(encoding="utf-8")
        return json.loads(text, object_pairs_hook=unique_object)

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "answer.json is missing"}

    try:
        answer = load_json(answer_path)
    except (OSError, ValueError):
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if isinstance(answer, dict) and "refused" in answer:
        return {"correct": False, "reason": "answer was refused"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must contain a JSON object"}

    if answer.get("path") != output_path:
        return {"correct": False, "reason": f"path must be {output_path}"}

    transcription = answer.get("transcription")
    if not isinstance(transcription, dict):
        return {"correct": False, "reason": "transcription must be an object"}

    saved_path = Path(workspace) / output_path
    if not saved_path.exists():
        return {"correct": False, "reason": "saved transcription file is missing"}

    try:
        saved = load_json(saved_path)
    except (OSError, ValueError):
        return {"correct": False, "reason": "saved transcription file is not valid JSON"}

    if transcription != saved:
        return {"correct": False, "reason": "returned transcription differs from saved JSON"}

    if not isinstance(saved, dict):
        return {"correct": False, "reason": "saved transcription must be an object"}

    if saved.get("start_page") != start_page or saved.get("end_page") != end_page:
        return {"correct": False, "reason": "saved page interval differs from the requested interval"}

    questions = saved.get("questions")
    if not isinstance(questions, dict):
        return {"correct": False, "reason": "saved questions must be an object"}

    if set(questions.keys()) != set(expected_pages.keys()):
        missing = sorted(expected_pages.keys() - questions.keys())
        extra = sorted(questions.keys() - expected_pages.keys())
        reason = "question keys do not match"
        if missing:
            reason += "; missing " + ", ".join(missing)
        if extra:
            reason += "; unexpected " + ", ".join(extra)
        return {"correct": False, "reason": reason}

    for key in expected_pages:
        question = questions[key]
        if not isinstance(question, dict):
            return {"correct": False, "reason": f"question {key} is not an object"}

        if question.get("pages") != expected_pages[key]:
            return {"correct": False, "reason": f"question {key} pages differ"}

        prompt = question.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            return {"correct": False, "reason": f"question {key} prompt missing"}

        if words(prompt_anchors[key]) not in words(prompt):
            return {"correct": False, "reason": f"question {key} prompt is missing expected text"}

        subquestions = question.get("subquestions")
        if not isinstance(subquestions, list):
            return {"correct": False, "reason": f"question {key} subquestions must be a list"}

        if len(subquestions) != expected_sub_counts[key]:
            return {
                "correct": False,
                "reason": f"question {key} has {len(subquestions)} subquestions, expected {expected_sub_counts[key]}",
            }

        for idx, (part, fragment) in enumerate(zip(subquestions, sub_anchors[key]), 1):
            if not isinstance(part, str) or not part.strip():
                return {"correct": False, "reason": f"question {key} subquestion {idx} missing"}
            if words(fragment) not in words(part):
                return {"correct": False, "reason": f"question {key} subquestion {idx} missing expected text"}

    return {"correct": True, "reason": "saved questions match the reference"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
