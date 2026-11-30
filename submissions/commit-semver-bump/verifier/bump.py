from .checks import raised, result, version, version_problem


def verify_input(value):
    problem = version_problem(value.current_version)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    if (output_value.current_version, output_value.level) != (input_value.current_version, input_value.level):
        return result(False, "the output is not for the requested version and level")
    want = raised(version(input_value.current_version), input_value.level)
    if output_value.next_version != want:
        return result(False, f"{input_value.level.value} after {input_value.current_version} is {want}", expected=want)
    return result(True, f"{input_value.current_version} -> {want}")
