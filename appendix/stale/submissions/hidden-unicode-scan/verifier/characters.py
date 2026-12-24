"""inspect_line's checks: each character listed is outside ASCII, where the line has one, as Unicode records it."""

import unicodedata

from .checks import CODEPOINT, case_problem, result


def verify_input(value):
    problem = case_problem(value.case)
    if problem:
        return result(False, problem)
    if value.line < 1:
        return result(False, f"line must be 1 or more, not {value.line}")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    if output_value.line != input_value.line:
        return result(False, f"asked for line {input_value.line}, got line {output_value.line}")
    previous = 0
    for character in output_value.characters:
        column = character.column
        if not previous < column <= output_value.length:
            return result(False, f"column {column} is out of order or past the line's {output_value.length}")
        previous = column
        if not CODEPOINT.fullmatch(character.codepoint):
            return result(False, f"column {column}: {character.codepoint!r} is not U+ and upper-case hex")
        char = chr(int(character.codepoint.removeprefix("U+"), 16))
        if char.isascii():
            return result(False, f"column {column} is ASCII, which inspect_line leaves out")
        if character.name != unicodedata.name(char, "") or character.category != unicodedata.category(char):
            return result(False, f"column {column}: {character.codepoint} is not named or classed as Unicode says")
    return result(True, "every character is as Unicode records it", characters=len(output_value.characters))
