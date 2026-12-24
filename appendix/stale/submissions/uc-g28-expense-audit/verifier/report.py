from .checks import compared, fixtures, plain, result


def verify_input(value):
    return result(True, "input is valid")  # a scenario Enum member is all the input there is


def verify_output(input_value, output_value, workspace):
    report = fixtures(plain(input_value)["scenario"])
    return compared("get_expense_report", plain(output_value), report)
