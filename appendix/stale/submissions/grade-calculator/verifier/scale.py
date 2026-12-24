"""letter_on_standard_scale: checked against the common scale it names, not the syllabus's."""

from .checks import result
from .rules import GRADES, number


def verify_input(value):
    percent = number(value.percent)
    if percent is None or not 0 <= percent <= 100:
        return result(False, f"percent must be a decimal string from 0 to 100, not {value.percent!r}")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    percent = number(input_value.percent)
    wanted = next((letter for letter, minimum in zip(GRADES, (90, 80, 70, 60), strict=True) if percent >= minimum), "F")
    if output_value.percent != input_value.percent:
        return result(False, "the percentage is not the one given")
    if output_value.letter.value != wanted:
        return result(False, f"{input_value.percent} is {wanted} on the standard scale, not {output_value.letter.value}")
    return result(True, "the letter is the standard scale's", letter=wanted)
