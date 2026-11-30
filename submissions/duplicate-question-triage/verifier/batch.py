"""read_batch: what the model is shown must be one whole batch, in order, with honest hints and no ids."""

from . import rules
from .checks import result


def _text_problem(where, title, excerpt):
    if not title.strip() or not excerpt.strip():
        return f"{where} has an empty title or excerpt"
    if len(excerpt) > rules.EXCERPT_CHARS:
        return f"{where} shows more than {rules.EXCERPT_CHARS} characters of its body"
    if rules.QUESTION_LINK.search(title) or rules.QUESTION_LINK.search(excerpt):
        return f"{where} shows a link to a question by its id"
    return None


def verify_input(value):
    if not rules.in_range(value.batch):
        return result(False, f"batch must be from 0 to {rules.BATCHES - 1}, not {value.batch}")
    return result(True, "the batch exists")


def verify_output(input_value, output_value, workspace):
    if output_value.batch != input_value.batch:
        return result(False, f"read batch {output_value.batch}, not the asked {input_value.batch}")
    if [question.position for question in output_value.questions] != rules.POSITIONS:
        return result(False, "the batch must hold exactly the questions q1 to q6, in order")
    for question in output_value.questions:
        name = question.position.value
        problem = _text_problem(f"question {name}", question.title, question.excerpt)
        if problem:
            return result(False, problem)
        if [candidate.slot for candidate in question.candidates] != rules.SLOTS:
            return result(False, f"question {name} must have exactly the candidates c1 to c5, in order")
        asked = question.title + " " + question.excerpt
        for candidate in question.candidates:
            where = f"question {name}'s candidate {candidate.slot.value}"
            problem = _text_problem(where, candidate.title, candidate.excerpt)
            if problem:
                return result(False, problem)
            expected = rules.word_overlap(asked, candidate.title + " " + candidate.excerpt)
            if candidate.word_overlap_hint != expected:
                return result(
                    False, f"{where} has word_overlap_hint {candidate.word_overlap_hint}, the texts give {expected}"
                )
    return result(True, f"batch {output_value.batch}: 6 questions with 5 candidates each, in order")
