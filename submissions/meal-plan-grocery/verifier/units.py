"""read_units: the unit table's rows asked for."""

from .checks import names_input, result, units_problem


def verify_input(value):
    return names_input(value.units, "units")


def verify_output(input_value, output_value, workspace):
    if [row.unit for row in output_value.rows] != input_value.units:
        return result(False, "the rows are not the units asked for, in order")
    problem = units_problem(output_value.rows)
    if problem:
        return result(False, problem)
    return result(True, "the units are read", units=len(output_value.rows))
