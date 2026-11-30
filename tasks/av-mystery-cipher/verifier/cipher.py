"""Checks for each tool's calls and for the crack-message submission against the pinned answer key."""

from collections import Counter

from .checks import (
    MAPPING,
    PUZZLE_ID,
    character_accuracy,
    gave_up_verdict,
    letters_counted,
    pattern_shift,
    result,
    shifts_problem,
    substitute_text,
)


def _puzzle_input(value):
    if not PUZZLE_ID.fullmatch(value.puzzle_id):
        return result(False, f"puzzle_id {value.puzzle_id!r} is not of the form cipher-NN")
    return result(True, "input is valid")


def key_problem(key):
    """What makes an answer key unusable, or None: it must encode its plaintext into its ciphertext."""
    if not key.plaintext:
        return "the plaintext is empty"
    if bool(key.mapping) == bool(key.shifts):
        return "it needs exactly one of a mapping or shifts"
    if key.mapping and not MAPPING.fullmatch(key.mapping):
        return "its mapping is not 26 lowercase letters"
    if key.shifts and shifts_problem(key.shifts):
        return shifts_problem(key.shifts)
    encoded = substitute_text(key.plaintext, key.mapping) if key.mapping else pattern_shift(key.plaintext, key.shifts)
    if encoded != key.ciphertext:
        return "its key does not encode the plaintext into the ciphertext"
    return None


class GetMessage:
    verify_input = staticmethod(_puzzle_input)

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        if output_value.puzzle_id != input_value.puzzle_id:
            return result(False, "the message is for a different puzzle")
        if not output_value.ciphertext:
            return result(False, "the ciphertext is empty")
        return result(True, "message returned")


class LetterFrequencies:
    @staticmethod
    def verify_input(value):
        if value.step < 1 or not 0 <= value.offset < value.step:
            return result(False, "step must be at least 1 and offset from 0 to step - 1")
        return result(True, "input is valid")

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        letters = letters_counted(input_value.text, input_value.step, input_value.offset)
        expected = sorted(Counter(letters).items(), key=lambda item: (-item[1], item[0]))
        given = [(count.letter, count.count) for count in output_value.counts]
        if given != expected or output_value.total_letters != len(letters):
            return result(False, "the letter counts do not match the text")
        return result(True, "letter counts match the text")


class Substitute:
    @staticmethod
    def verify_input(value):
        if not MAPPING.fullmatch(value.mapping):
            return result(False, "mapping must be exactly 26 lowercase letters")
        return result(True, "input is valid")

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        if output_value.text != substitute_text(input_value.text, input_value.mapping):
            return result(False, "the output is not the text under the mapping")
        return result(True, "mapping applied")


class ShiftByPattern:
    @staticmethod
    def verify_input(value):
        problem = shifts_problem(value.shifts)
        return result(False, problem) if problem else result(True, "input is valid")

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        if output_value.text != pattern_shift(input_value.text, input_value.shifts):
            return result(False, "the output is not the text under the shifts")
        return result(True, "shifts applied")


class AnswerKey:
    verify_input = staticmethod(_puzzle_input)

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        problem = key_problem(output_value)
        if problem:
            return result(False, f"the answer key is inconsistent: {problem}")
        return result(True, "answer key is consistent")


def verify_get_message(arguments, output, reference, workspace):
    return GetMessage.verify_output(arguments, output, workspace)


def _judge(arguments, output, reference, workspace):
    """Valid only for the exact plaintext and method; score 0.2 x method + 0.8 x character accuracy."""
    if reference is None:
        return result(False, "no answer key was pinned, so the submission cannot be judged")
    problem = key_problem(reference)
    if problem:
        return result(False, f"the answer key is unusable: {problem}")
    # Affine is a letter-for-letter substitution, so the general name counts for it too.
    method_ok = output.method == reference.method or (
        reference.method.value == "affine" and output.method.value == "substitution"
    )
    accuracy, first = character_accuracy(output.plaintext, reference.plaintext)
    if not output.plaintext:
        accuracy = 0.0
    score = round(0.2 * method_ok + 0.8 * accuracy, 4)
    details = {
        "method_correct": method_ok,
        "true_method": reference.method.value,
        "character_accuracy": round(accuracy, 4),
        "first_mismatch": first,
    }
    wrong = [] if method_ok else [f"method ({output.method.value}, not {reference.method.value})"]
    if not output.plaintext:
        wrong.append("plaintext (empty)")
    elif first != -1:
        wrong.append(f"plaintext (first wrong character at index {first})")
    if wrong:
        return result(False, "wrong " + ", ".join(wrong), score=score, **details)
    return result(True, "the message is cracked: method and plaintext match exactly", score=1.0, **details)


def verify_crack(arguments, output, reference, workspace):
    return gave_up_verdict(_judge(arguments, output, reference, workspace), output)
