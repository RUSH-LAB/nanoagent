"""read_battles's and battle_record's checks: the case asked for, with a usable log."""

from .checks import case_problem, finite, result


def verify_input(value):
    problem = case_problem(value.case)
    if problem:
        return result(False, problem)
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, f"asked for case {input_value.case}, got case {output_value.case}")
    if not (finite(output_value.k_factor) and output_value.k_factor > 0):
        return result(False, "the K factor must be a positive number")
    if not finite(output_value.initial_rating):
        return result(False, "the initial rating must be a finite number")
    if not output_value.battles:
        return result(False, "the log holds no battle")
    for battle in output_value.battles:
        if not (battle.battle_id and battle.model_a and battle.model_b):
            return result(False, "every record names its battle_id and both models")
    return result(True, "the log is well formed", battles=len(output_value.battles))
